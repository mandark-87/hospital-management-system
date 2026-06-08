# ============================================================
#  routes/doctors.py — Doctor API Endpoints
#  TIER 2: BACKEND LAYER
# ============================================================

from flask import Blueprint, request, jsonify
from models.db_models import db, Doctor

doctors_bp = Blueprint('doctors', __name__)

# ============================================================
# ROUTE 1: GET ALL DOCTORS
# GET /api/doctors/
# ============================================================

@doctors_bp.route('/', methods=['GET'])
def get_all_doctors():
    """
    Returns all active doctors.
    Frontend calls this to populate the "Choose a Doctor" dropdown.

    QUERY PARAMETERS (optional filters):
    /api/doctors/?specialization=Cardiologist
    /api/doctors/?name=Ramesh
    """

    # QUERY PARAMETERS: extra filters in the URL after '?'
    # request.args.get() reads them safely (returns None if not present)
    specialization = request.args.get('specialization')
    name_search    = request.args.get('name')

    # Start with base query: get all active doctors
    # Doctor.query = SELECT * FROM doctors
    query = Doctor.query.filter_by(is_active=True)

    # Add filters if provided
    # WHAT IS .filter()?
    # It adds WHERE conditions to the SQL query dynamically
    if specialization:
        # ilike = case-insensitive LIKE (search)
        # %specialization% = contains this text anywhere
        query = query.filter(Doctor.specialization.ilike(f'%{specialization}%'))

    if name_search:
        query = query.filter(Doctor.name.ilike(f'%{name_search}%'))

    # .all() executes the query and returns a list of Doctor objects
    doctors = query.all()

    return jsonify({
        'status': 'success',
        'count': len(doctors),
        'doctors': [doc.to_dict() for doc in doctors]
    }), 200


# ============================================================
# ROUTE 2: GET A SINGLE DOCTOR BY ID
# GET /api/doctors/<doctor_id>
# ============================================================

@doctors_bp.route('/<int:doctor_id>', methods=['GET'])
def get_doctor(doctor_id):
    """
    <int:doctor_id> = URL parameter
    The 'int:' part means Flask converts it to integer automatically.

    Example: GET /api/doctors/3 → doctor_id = 3
    """

    # .get(id) = SELECT * FROM doctors WHERE id = ?
    # Returns None if not found
    doctor = Doctor.query.get(doctor_id)

    if not doctor:
        return jsonify({
            'error': f'Doctor with id {doctor_id} not found',
            'status': 'fail'
        }), 404  # 404 = Not Found

    return jsonify({
        'status': 'success',
        'doctor': doctor.to_dict()
    }), 200


# ============================================================
# ROUTE 3: GET ALL SPECIALIZATIONS (for dropdown)
# GET /api/doctors/specializations
# ============================================================

@doctors_bp.route('/specializations', methods=['GET'])
def get_specializations():
    """
    Returns a list of all unique specializations.
    Used to populate the "Filter by Specialty" dropdown in frontend.
    """

    # db.session.query() with .distinct() = SELECT DISTINCT specialization
    # This gets only unique values, no duplicates
    results = db.session.query(Doctor.specialization).distinct().all()

    # results is a list of tuples: [('Cardiologist',), ('Neurologist',)...]
    # We extract just the string from each tuple
    specializations = [r[0] for r in results]

    return jsonify({
        'status': 'success',
        'specializations': specializations
    }), 200


# ============================================================
# ROUTE 4: GET AVAILABLE TIME SLOTS
# GET /api/doctors/<doctor_id>/slots?date=2024-03-15
# ============================================================

@doctors_bp.route('/<int:doctor_id>/slots', methods=['GET'])
def get_available_slots(doctor_id):
    """
    Returns available time slots for a doctor on a specific date.
    Frontend shows these slots for patient to choose from.
    """
    from models.db_models import Appointment

    date = request.args.get('date')
    if not date:
        return jsonify({'error': 'Date is required'}), 400

    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404

    # All possible time slots in a day
    all_slots = [
        '09:00 AM', '09:30 AM', '10:00 AM', '10:30 AM',
        '11:00 AM', '11:30 AM', '12:00 PM',
        '02:00 PM', '02:30 PM', '03:00 PM', '03:30 PM',
        '04:00 PM', '04:30 PM', '05:00 PM'
    ]

    # Find already booked slots for this doctor on this date
    # This is a SQL query using SQLAlchemy
    booked = Appointment.query.filter_by(
        doctor_id=doctor_id,
        appointment_date=date
    ).filter(
        Appointment.status.in_(['Pending', 'Confirmed'])
        # .in_() = WHERE status IN ('Pending', 'Confirmed')
    ).all()

    # Get list of booked time slots
    booked_slots = [appt.time_slot for appt in booked]

    # Filter out booked slots → only return available ones
    # List comprehension with condition:
    available_slots = [slot for slot in all_slots if slot not in booked_slots]

    return jsonify({
        'status': 'success',
        'doctor_id': doctor_id,
        'date': date,
        'available_slots': available_slots,
        'booked_slots': booked_slots
    }), 200
