# ============================================================
#  routes/appointments.py — Appointment API Endpoints
# ============================================================

from flask import Blueprint, request, jsonify
from models.db_models import db, Appointment, Doctor, Patient
import jwt, datetime
from config import Config
from functools import wraps

appointments_bp = Blueprint('appointments', __name__)

# Reusable token check (same as in patients.py)
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(' ')[1]
        if not token:
            return jsonify({'error': 'Token missing'}), 401
        try:
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            current_patient = Patient.query.get(data['patient_id'])
        except:
            return jsonify({'error': 'Invalid or expired token'}), 401
        return f(current_patient, *args, **kwargs)
    return decorated

# ============================================================
# ROUTE 1: BOOK AN APPOINTMENT (Protected)
# POST /api/appointments/book
# ============================================================

@appointments_bp.route('/book', methods=['POST'])
@token_required
def book_appointment(current_patient):
    """
    Books a new appointment for the logged-in patient.

    REQUEST BODY:
    {
        "doctor_id": 2,
        "appointment_date": "2024-03-20",
        "time_slot": "10:00 AM",
        "symptoms": "Fever and headache for 2 days"
    }
    """
    data = request.get_json(force=True)

    # Validate required fields
    required = ['doctor_id', 'appointment_date', 'time_slot']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    # Check if doctor exists
    doctor = Doctor.query.get(data['doctor_id'])
    if not doctor or not doctor.is_active:
        return jsonify({'error': 'Doctor not found or unavailable'}), 404

    # Check if slot is already booked
    # This prevents double-booking (business logic!)
    existing = Appointment.query.filter_by(
        doctor_id        = data['doctor_id'],
        appointment_date = data['appointment_date'],
        time_slot        = data['time_slot']
    ).filter(
        Appointment.status.in_(['Pending', 'Confirmed'])
    ).first()

    if existing:
        return jsonify({
            'error': 'This time slot is already booked. Please choose another.',
            'status': 'fail'
        }), 409

    # Create the appointment
    new_appointment = Appointment(
        patient_id       = current_patient.id,
        doctor_id        = data['doctor_id'],
        appointment_date = data['appointment_date'],
        time_slot        = data['time_slot'],
        symptoms         = data.get('symptoms', ''),
        status           = 'Pending'
    )

    try:
        db.session.add(new_appointment)
        db.session.commit()
        return jsonify({
            'message': 'Appointment booked successfully!',
            'status': 'success',
            'appointment': new_appointment.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Booking failed. Try again.'}), 500

# ============================================================
# ROUTE 2: CANCEL APPOINTMENT (Protected)
# PUT /api/appointments/<id>/cancel
# ============================================================

@appointments_bp.route('/<int:appt_id>/cancel', methods=['PUT'])
@token_required
def cancel_appointment(current_patient, appt_id):
    """
    Cancel an appointment.
    Patient can only cancel THEIR OWN appointments.
    This is an important AUTHORIZATION check!

    DIFFERENCE: Authentication vs Authorization
    Authentication = Are you logged in? (who are you?)
    Authorization  = Do you have permission? (what can you do?)
    """

    appointment = Appointment.query.get(appt_id)

    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    # AUTHORIZATION CHECK: Is this appointment owned by this patient?
    if appointment.patient_id != current_patient.id:
        return jsonify({
            'error': 'Unauthorized! You can only cancel your own appointments.',
            'status': 'fail'
        }), 403  # 403 = Forbidden (authenticated but not authorized)

    # Can only cancel Pending or Confirmed appointments
    if appointment.status in ['Cancelled', 'Completed']:
        return jsonify({
            'error': f'Cannot cancel a {appointment.status} appointment',
            'status': 'fail'
        }), 400

    appointment.status = 'Cancelled'

    try:
        db.session.commit()
        return jsonify({
            'message': 'Appointment cancelled successfully.',
            'status': 'success'
        }), 200
    except:
        db.session.rollback()
        return jsonify({'error': 'Cancellation failed'}), 500

# ============================================================
#  routes/admin.py — Admin API Endpoints
# ============================================================
# NOTE: Normally this is a separate file. Combined here for brevity.

from flask import Blueprint
admin_bp = Blueprint('admin', __name__)

def admin_token_required(f):
    """Separate token check for admin routes"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(' ')[1]
        if not token:
            return jsonify({'error': 'Admin token missing'}), 401
        try:
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            if data.get('role') != 'admin':
                return jsonify({'error': 'Admin access required'}), 403
        except:
            return jsonify({'error': 'Invalid token'}), 401
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/dashboard', methods=['GET'])
@admin_token_required
def dashboard():
    """
    Admin dashboard stats.
    GET /api/admin/dashboard
    Shows counts and summaries for the hospital.
    """

    # COUNT queries — very common in dashboards
    total_patients     = Patient.query.count()
    total_doctors      = Doctor.query.filter_by(is_active=True).count()
    total_appointments = Appointment.query.count()

    # Count by status
    pending_count   = Appointment.query.filter_by(status='Pending').count()
    confirmed_count = Appointment.query.filter_by(status='Confirmed').count()
    cancelled_count = Appointment.query.filter_by(status='Cancelled').count()
    completed_count = Appointment.query.filter_by(status='Completed').count()

    # Today's appointments
    today = datetime.date.today()
    today_appointments = Appointment.query.filter_by(
        appointment_date=today
    ).count()

    return jsonify({
        'status': 'success',
        'stats': {
            'total_patients':     total_patients,
            'total_doctors':      total_doctors,
            'total_appointments': total_appointments,
            'today_appointments': today_appointments,
            'by_status': {
                'pending':   pending_count,
                'confirmed': confirmed_count,
                'cancelled': cancelled_count,
                'completed': completed_count
            }
        }
    }), 200

@admin_bp.route('/appointments', methods=['GET'])
@admin_token_required
def all_appointments():
    """Admin can see ALL appointments"""
    appointments = Appointment.query.order_by(
        Appointment.appointment_date.desc()  # Sort newest first
    ).all()

    return jsonify({
        'status': 'success',
        'count': len(appointments),
        'appointments': [a.to_dict() for a in appointments]
    }), 200

@admin_bp.route('/appointments/<int:appt_id>/status', methods=['PUT'])
@admin_token_required
def update_appointment_status(appt_id):
    """Admin updates appointment status (Confirm/Complete)"""
    data = request.get_json(force=True)
    new_status = data.get('status')

    valid_statuses = ['Pending', 'Confirmed', 'Cancelled', 'Completed']
    if new_status not in valid_statuses:
        return jsonify({'error': f'Status must be one of: {valid_statuses}'}), 400

    appointment = Appointment.query.get(appt_id)
    if not appointment:
        return jsonify({'error': 'Appointment not found'}), 404

    appointment.status = new_status

    # Add prescription if provided
    if 'prescription' in data:
        appointment.prescription = data['prescription']

    try:
        db.session.commit()
        return jsonify({
            'message': f'Appointment status updated to {new_status}',
            'appointment': appointment.to_dict()
        }), 200
    except:
        db.session.rollback()
        return jsonify({'error': 'Update failed'}), 500

# ============================================================
# KEY CONCEPTS LEARNED:
# 1. Business logic — preventing double booking
# 2. Authentication vs Authorization (403 vs 401)
# 3. SQL COUNT queries for dashboard stats
# 4. .order_by() — sorting results
# 5. Admin role-based access control
# 6. PUT for partial updates (status change)
# ============================================================
