from datetime import datetime
from flask import Blueprint, request, jsonify
from app.models import db, Property, Booking, User
from app.utils import token_required

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/properties', methods=['GET'])
def list_properties():
    """list all available properties."""
    try:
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
        return jsonify({'properties': output}), 200
    except Exception as e:
        return jsonify({'message': 'Failed to retrieve properties.', 'error': str(e)}), 500

@booking_bp.route('/bookings', methods=['POST'])
@token_required
def create_booking(current_user: User):
    """
    Creates a new booking for a property.
    Expects JSON data with property_id, start_date, and end_date.
    """
    data = request.get_json()

    if not data or 'property_id' not in data or 'start_date' not in data or 'end_date' not in data:
        return jsonify({'message': 'Missing booking details.'}), 400

    property_id = data.get('property_id')
    try:
        start_date = datetime.strptime(data.get('start_date'), '%Y-%m-%d')
        end_date = datetime.strptime(data.get('end_date'), '%Y-%m-%d')
    except ValueError:
        return jsonify({'message': 'Invalid date format. Use YYYY-MM-DD.'}), 400

    if start_date >= end_date:
        return jsonify({'message': 'End date must be after start date.'}), 400

    property_exists = Property.query.get(property_id)
    if not property_exists:
        return jsonify({'message': f'Property with ID {property_id} not found.'}), 404

    booking = Booking(
        property_id=property_id,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
        status='booked'
    )

    try:
        db.session.add(booking)
        db.session.commit()
        return jsonify({
            'message': 'Booking created successfully.',
            'booking': {
                'id': booking.id,
                'property_id': booking.property_id,
                'user_id': booking.user_id,
                'start_date': booking.start_date.strftime('%Y-%m-%d'),
                'end_date': booking.end_date.strftime('%Y-%m-%d'),
                'status': booking.status
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Failed to create booking.', 'error': str(e)}), 500

@booking_bp.route('/bookings/my', methods=['GET'])
@token_required
def get_my_bookings(current_user: User):
    """Retrieves all bookings made by the current user."""
    try:
        bookings = Booking.query.filter_by(user_id=current_user.id).all()
        output = []
        for b in bookings:
            output.append({
                'id': b.id,
                'property_id': b.property_id,
                'property_name': b.property.name,
                'start_date': b.start_date.strftime('%Y-%m-%d'),
                'end_date': b.end_date.strftime('%Y-%m-%d'),
                'status': b.status
            })
        return jsonify({'bookings': output}), 200
    except Exception as e:
        return jsonify({'message': 'Failed to retrieve bookings.', 'error': str(e)}), 500