from typing import Tuple
from flask import Flask, request, jsonify, Response

from models import UserRole
from services.booking import BookingService, BookingServiceError

app = Flask(__name__)

# Mock database interaction for demonstration purposes
MOCK_DB: dict = {
    "bookings": [],
    "health_cards": [],
    "reports": []
}

@app.route("/admin/health-card/publish", methods=["POST"])
def admin_publish_health_card() -> Tuple[Response, int]:
    """
    Endpoint for Admin to publish a health card with a configurable value.
    Assumes admin authentication payload in request header for demonstration.
    """
    # Demonstration authentication check
    auth_role = request.headers.get("X-User-Role")
    if auth_role != UserRole.ADMIN:
        return jsonify({"error": "Unauthorized Access"}), 403

    data = request.get_json()
    if not data or "value" not in data or "booking_id" not in data:
        return jsonify({"error": "Missing required data: booking_id, value"}), 400

    health_card = {
        "id": len(MOCK_DB["health_cards"]) + 1,
        "booking_id": data["booking_id"],
        "value": data["value"],
        "published_at": "2023-10-27T10:00:00Z" # Mock timestamp
    }
    MOCK_DB["health_cards"].append(health_card)

    return jsonify({"message": "Health card published successfully", "health_card": health_card}), 201

@app.route("/owner/booking/create", methods=["POST"])
def owner_create_booking() -> Tuple[Response, int]:
    """
    Endpoint for Owner to create a new service booking.
    Handles building selection, fee calculation, location, and defect description.
    """
    # Demonstration authentication check implies user id 1 is the owner
    owner_id = 1 
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid request payload"}), 400

    city = data.get("city")
    category = data.get("building_category")
    address = data.get("location_address")
    description = data.get("defect_description")

    if not all([city, category, address, description]):
        return jsonify({"error": "Missing missing booking parameters"}), 400

    try:
        BookingService.validate_booking_data(city, category)
        fee = BookingService.calculate_inspection_fee(category)
        
        booking_record = BookingService.prepare_booking_params(
            owner_id=owner_id,
            city=city,
            building_category=category,
            location_address=address,
            defect_description=description
        )
        
        # Add fee and mock id
        booking_id = len(MOCK_DB["bookings"]) + 1
        booking_record["id"] = booking_id
        booking_record["inspection_fee"] = fee
        
        MOCK_DB["bookings"].append(booking_record)
        
        return jsonify({"message": "Booking created successfully", "booking_id": booking_id, "inspection_fee": fee}), 201

    except BookingServiceError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/technician/report/submit", methods=["POST"])
def technician_submit_report() -> Tuple[Response, int]:
    """
    Endpoint for Technician to submit an inspection report for a booking.
    """
    # Demonstration authentication check
    auth_role = request.headers.get("X-User-Role")
    if auth_role != UserRole.TECHNICIAN:
        return jsonify({"error": "Unauthorized Access"}), 403

    data = request.get_json()
    if not data or "booking_id" not in data or "content" not in data:
        return jsonify({"error": "Missing required data: booking_id, content"}), 400

    report = {
        "id": len(MOCK_DB["reports"]) + 1,
        "booking_id": data["booking_id"],
        "content": data["content"],
        "submitted_at": "2023-10-27T12:00:00Z" # Mock timestamp
    }
    MOCK_DB["reports"].append(report)

    return jsonify({"message": "Inspection report submitted successfully", "report": report}), 201

if __name__ == "__main__":
    # In a real production environment, use a WSGI server like Gunicorn
    app.run(host="0.0.0.0", port=5000, debug=False)