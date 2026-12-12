from functools import wraps
from typing import Callable, Any
from flask import request, jsonify, current_app
import jwt
from models import User

def generate_token(user_id: int, role: str) -> str:
    """
    Generates a JWT token for a user.

    Args:
        user_id (int): The ID of the user.
        role (str): The role of the user (admin, owner, technician).

    Returns:
        str: The generated JWT token string.
    """
    try:
        payload = {
            'user_id': user_id,
            'role': role
        }
        token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
        return token
    except Exception as e:
        current_app.logger.error(f"Error generating token: {e}")
        raise

def token_required(f: Callable[..., Any]) -> Callable[..., Any]:
    """
    Decorator to protect routes from unauthorized access via JWT.

    Expects the token in the 'Authorization' header with 'Bearer <token>' format.
    """
    @wraps(f)
    def decorated(*args: Any, **kwargs: Any) -> Any:
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'message': 'Invalid token format.'}), 401

        if not token:
            return jsonify({'message': 'Token is missing.'}), 401

        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            if not current_user:
                 return jsonify({'message': 'User not found.'}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired.'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token.'}), 401
        except Exception as e:
            current_app.logger.error(f"Error decoding token: {e}")
            return jsonify({'message': 'Authentication failed.'}), 500

        return f(current_user, *args, **kwargs)

    return decorated

def role_required(role_name: str) -> Callable[..., Any]:
    """
    Decorator to restrict access based on user role.

    Usage: @role_required('admin')
    Must be used AFTER @token_required.
    """
    def decorator(f: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(f)
        def decorated(current_user: User, *args: Any, **kwargs: Any) -> Any:
            if current_user.role != role_name:
                return jsonify({'message': f'Access restricted to {role_name} only.'}), 403
            return f(current_user, *args, **kwargs)
        return decorated
    return decorator