from flask import Blueprint, request, jsonify, Response
from app.models import db, User, Property
from app.utils import token_required

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/users', methods=['POST'])
@token_required
def create_user() -> Response:
    """
    Creates a new user. Only accessible by admins.
    """
    auth_data = getattr(request, 'current_user_data', None)
    if not auth_data or auth_data.get('role') != 'admin':
        return jsonify({'message': 'Permission denied. Admins only.'}), 403

    data = request.get_json()
    if not data or not all(k in data for k in ('username', 'email', 'password', 'role')):
        return jsonify({'message': 'Missing required fields.'}), 400

    username = data['username']
    email = data['email']
    password = data['password']
    role = data['role']

    if role not in ['admin', 'owner', 'technician', 'customer']:
        return jsonify({'message': 'Invalid role specified.'}), 400

    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({'message': 'User with this username or email already exists.'}), 409

    try:
        new_user = User(username=username, email=email, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'message': f'User {username} created successfully.', 'user_id': new_user.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Internal server error while creating user.'}), 500

@admin_bp.route('/users', methods=['GET'])
@token_required
def list_users() -> Response:
    """
    Lists all users. Only accessible by admins.
    """
    auth_data = getattr(request, 'current_user_data', None)
    if not auth_data or auth_data.get('role') != 'admin':
        return jsonify({'message': 'Permission denied. Admins only.'}), 403

    users = User.query.all()
    output = []
    for user in users:
        user_data = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role
        }
        output.append(user_data)
    return jsonify(output), 200

@admin_bp.route('/properties', methods=['GET'])
@token_required
def list_properties() -> Response:
    """
    Lists all properties. Open for admins to oversee.
    """
    auth_data = getattr(request, 'current_user_data', None)
    if not auth_data or auth_data.get('role') != 'admin':
        return jsonify({'message': 'Permission denied. Admins only.'}), 403

    properties = Property.query.all()
    output = []
    for prop in properties:
        prop_data = {
            'id': prop.id,
            'name': prop.name,
            'address': prop.address,
            'owner_id': prop.owner_id
        }
        output.append(prop_data)
    return jsonify(output), 200