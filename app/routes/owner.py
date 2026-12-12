from flask import Blueprint, request, jsonify
from models import db, Property, Booking
from utils import token_required

owner_bp = Blueprint('owner', __name__)

@owner_bp.route('/properties', methods=['POST'])
@token_required
def add_property() -> tuple:
    """
    Enables an owner to register a new property.
    Expects JSON containing 'name' and 'address'.
    """
    data = request.get_json()
    if not data or not data.get('name') or not data.get('address'):
        return jsonify({'message': 'Missing property name or address.'}), 400

    new_property = Property(
        name=data['name'],
        address=data['address'],
        owner_id=request.current_user.id
    )

    try:
        db.session.add(new_property)
        db.session.commit()
        return jsonify({'message': 'Property added successfully.', 'property_id': new_property.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to add property.', 'error': str(e)}), 500

@owner_bp.route('/properties', methods=['GET'])
@token_required
def list_my_properties() -> tuple:
    """Returns a list of properties owned by the current user."""
    properties = Property.query.filter_by(owner_id=request.current_user.id).all()
    output = []
    for prop in properties:
        prop_data = {
            'id': prop.id,
            'name': prop.name,
            'address': prop.address
        }
        output.append(prop_data)
    
    return jsonify({'properties': output}), 200

@owner_bp.route('/bookings', methods=['GET'])
@token_required
def view_my_bookings() -> tuple:
    """Returns all bookings for properties owned by the current user."""
    bookings = Booking.query.join(Property).filter(Property.owner_id == request.current_user.id).all()
    
    output = []
    for booking in bookings:
        booking_data = {
            'id': booking.id,
            'start_date': booking.start_date.isoformat(),
            'end_date': booking.end_date.isoformat(),
            'status': booking.status,
            'property_name': booking.property.name,
            'customer_username': booking.customer.username
        }
        output.append(booking_data)
        
    return jsonify({'bookings': output}), 200