from flask import Blueprint, request, jsonify, current_app
from app.models import db, DamageReport, Property
from app.utils import token_required

technician_bp = Blueprint('technician', __name__)

@technician_bp.route('/reports', methods=['POST'])
@token_required
def report_damage(current_user):
    """
    Creates a new damage report.
    Expects JSON payload with property_id and description.
    """
    if current_user.role != 'technician':
        return jsonify({'message': 'Unauthorized. Technician role required.'}), 403

    data = request.get_json()
    if not data or not data.get('property_id') or not data.get('description'):
        return jsonify({'message': 'Missing property_id or description.'}), 400

    property_id = data.get('property_id')
    description = data.get('description')

    target_property = Property.query.get(property_id)
    if not target_property:
        return jsonify({'message': f'Property id {property_id} not found.'}), 404

    try:
        new_report = DamageReport(
            property_id=property_id,
            reporter_id=current_user.id,
            description=description,
            status='reported'
        )
        db.session.add(new_report)
        db.session.commit()
        return jsonify({'message': 'Damage report submitted successfully.', 'report_id': new_report.id}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error submitting damage report: {e}")
        return jsonify({'message': 'An internal error occurred.'}), 500

@technician_bp.route('/reports', methods=['GET'])
@token_required
def view_assigned_reports(current_user):
    """Retrieves all damage reports submitted by this technician."""
    if current_user.role != 'technician':
        return jsonify({'message': 'Unauthorized. Technician role required.'}), 403

    try:
        reports = DamageReport.query.filter_by(reporter_id=current_user.id).all()
        output = []
        for report in reports:
            output.append({
                'id': report.id,
                'property_id': report.property_id,
                'property_name': report.property.name,
                'description': report.description,
                'status': report.status,
                'created_at': report.created_at.isoformat()
            })
        return jsonify(output), 200
    except Exception as e:
        current_app.logger.error(f"Error fetching damage reports: {e}")
        return jsonify({'message': 'An internal error occurred.'}), 500

@technician_bp.route('/reports/<int:report_id>', methods=['PATCH'])
@token_required
def update_report_status(current_user, report_id: int):
    """
    Updates the status of a damage report.
    Expects JSON payload with status.
    """
    if current_user.role != 'technician':
        return jsonify({'message': 'Unauthorized. Technician role required.'}), 403

    data = request.get_json()
    if not data or not data.get('status'):
        return jsonify({'message': 'Missing status.'}), 400

    new_status = data.get('status')
    valid_statuses = ['reported', 'in_progress', 'resolved']
    if new_status not in valid_statuses:
         return jsonify({'message': f'Invalid status. Must be one of {valid_statuses}'}), 400

    report = DamageReport.query.get(report_id)
    if not report:
        return jsonify({'message': f'Damage report id {report_id} not found.'}), 404

    if report.reporter_id != current_user.id:
        return jsonify({'message': 'Unauthorized. You cannot modify reports submitted by others.'}), 403

    try:
        report.status = new_status
        db.session.commit()
        return jsonify({'message': 'Status updated successfully.'}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error updating damage report status: {e}")
        return jsonify({'message': 'An internal error occurred.'}), 500