# ============================================================
#  routes/patients.py — Patient API Endpoints
#  TIER 2: BACKEND LAYER
# ============================================================

# WHAT ARE ROUTES?
# Routes are URLs that our API exposes.
# When frontend sends a request to a URL, the matching route handles it.
#
# HTTP METHODS (CRUD Operations):
# POST   → Create  (Register, Login, Add data)
# GET    → Read    (Fetch/Get data)
# PUT    → Update  (Edit existing data)
# DELETE → Delete  (Remove data)
#
# REST API CONVENTION:
# /api/patients          GET  → get all patients
# /api/patients/5        GET  → get patient with id=5
# /api/patients/register POST → register new patient
# /api/patients/login    POST → login

from flask import Blueprint, request, jsonify
# Blueprint = group of related routes
# request   = access incoming request data (body, headers)
# jsonify   = convert Python dict to JSON response

from models.db_models import db, Patient
import jwt                          # For generating login tokens
import datetime
from functools import wraps         # For creating decorators
from config import Config

# ============================================================
# CREATE BLUEPRINT
# This groups all patient routes together.
# 'patients' is the blueprint name (used internally)
# ============================================================
patients_bp = Blueprint('patients', __name__)

# ============================================================
# HELPER: JWT TOKEN VERIFICATION (Middleware)
# ============================================================

# WHAT IS MIDDLEWARE?
# Middleware runs BETWEEN the request and the route handler.
# Here we use it to protect routes that need login.
# If user is not logged in → block access, return error.

def token_required(f):
    """
    DECORATOR to protect routes.
    Usage: add @token_required above any route that needs login.

    HOW JWT WORKS:
    1. User logs in → server gives them a TOKEN (like a wristband at an event)
    2. User sends token with every request in the header
    3. Server checks if token is valid → allows or blocks access
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Token is sent in request header as: Authorization: Bearer <token>
        if 'Authorization' in request.headers:
            # Split "Bearer <token>" → take just the token part
            token = request.headers['Authorization'].split(' ')[1]

        if not token:
            return jsonify({'error': 'Token is missing! Please login.'}), 401

        try:
            # Decode the token using our secret key
            # This verifies the token is genuine and not expired
            data = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])

            # Get the patient from database using id stored in token
            current_patient = Patient.query.get(data['patient_id'])

        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired! Please login again.'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token! Please login.'}), 401

        # Pass current_patient to the route function
        return f(current_patient, *args, **kwargs)

    return decorated

# ============================================================
# ROUTE 1: REGISTER A NEW PATIENT
# POST /api/patients/register
# ============================================================

@patients_bp.route('/register', methods=['POST'])
def register():
    """
    HOW THIS WORKS:
    1. Frontend sends patient data as JSON in request body
    2. We validate the data
    3. Check if email already exists
    4. Hash the password
    5. Save to database
    6. Return success response

    REQUEST BODY (JSON):
    {
        "name": "Mandar Patil",
        "email": "mandar@email.com",
        "phone": "9876543210",
        "password": "mypassword",
        "gender": "Male",
        "date_of_birth": "2000-05-15",
        "address": "Hubli, Karnataka"
    }
    """

    # STEP 1: Get JSON data from request body
    # request.get_json() parses the incoming JSON
    # force=True means even without Content-Type header, parse as JSON
    data = request.get_json(force=True)

    # STEP 2: Validate required fields
    # We check if all necessary fields are present
    required_fields = ['name', 'email', 'phone', 'password', 'gender']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({
                'error': f'"{field}" is required',
                'status': 'fail'
            }), 400   # 400 = Bad Request (client sent wrong/incomplete data)

    # STEP 3: Check if email already registered
    # Patient.query.filter_by() = SELECT * FROM patients WHERE email = ?
    existing_patient = Patient.query.filter_by(email=data['email']).first()
    if existing_patient:
        return jsonify({
            'error': 'Email already registered. Please login.',
            'status': 'fail'
        }), 409  # 409 = Conflict

    # STEP 4: Create new Patient object (using our Model)
    new_patient = Patient(
        name   = data['name'],
        email  = data['email'].lower(),   # Store emails in lowercase
        phone  = data['phone'],
        gender = data['gender'],
        date_of_birth = data.get('date_of_birth'),  # .get() = optional field
        address       = data.get('address')
    )

    # STEP 5: Hash the password (never store plain text!)
    new_patient.set_password(data['password'])

    # STEP 6: Save to database
    # db.session = database transaction
    # add()    → prepare to insert
    # commit() → actually execute the INSERT
    try:
        db.session.add(new_patient)
        db.session.commit()

        return jsonify({
            'message': 'Registration successful!',
            'status': 'success',
            'patient': new_patient.to_dict()
        }), 201  # 201 = Created successfully

    except Exception as e:
        # If something goes wrong, rollback (undo) the transaction
        db.session.rollback()
        return jsonify({
            'error': 'Registration failed. Please try again.',
            'status': 'fail'
        }), 500  # 500 = Internal Server Error

# ============================================================
# ROUTE 2: LOGIN
# POST /api/patients/login
# ============================================================

@patients_bp.route('/login', methods=['POST'])
def login():
    """
    HOW THIS WORKS:
    1. Patient sends email + password
    2. Find patient by email in DB
    3. Verify password (compare with hash)
    4. Generate JWT token
    5. Return token to frontend (frontend stores it for future requests)

    REQUEST BODY:
    {
        "email": "mandar@email.com",
        "password": "mypassword"
    }
    """

    data = request.get_json(force=True)

    # Validate required fields
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400

    # Find patient by email
    # .filter_by() → WHERE clause in SQL
    # .first()     → get first result (or None if not found)
    patient = Patient.query.filter_by(email=data['email'].lower()).first()

    # Check if patient exists AND password is correct
    if not patient or not patient.check_password(data['password']):
        return jsonify({
            'error': 'Invalid email or password',
            'status': 'fail'
        }), 401  # 401 = Unauthorized

    # Generate JWT Token
    # WHAT IS jwt.encode()?
    # It creates a token containing:
    #   - patient_id: so we know WHO is logged in
    #   - exp: expiry time (token dies after 24 hours)
    token = jwt.encode({
        'patient_id': patient.id,
        'email': patient.email,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=Config.JWT_EXPIRY)
    }, Config.JWT_SECRET_KEY, algorithm='HS256')

    return jsonify({
        'message': f'Welcome back, {patient.name}!',
        'status': 'success',
        'token': token,          # Frontend stores this in localStorage
        'patient': patient.to_dict()
    }), 200  # 200 = OK

# ============================================================
# ROUTE 3: GET PATIENT PROFILE (Protected Route)
# GET /api/patients/profile
# ============================================================

@patients_bp.route('/profile', methods=['GET'])
@token_required  # This route needs login — checks JWT token
def get_profile(current_patient):
    """
    @token_required decorator:
    - Checks if valid token is in request header
    - If yes → passes current_patient to this function
    - If no  → returns 401 error automatically
    """
    return jsonify({
        'status': 'success',
        'patient': current_patient.to_dict()
    }), 200

# ============================================================
# ROUTE 4: UPDATE PATIENT PROFILE (Protected)
# PUT /api/patients/profile
# ============================================================

@patients_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_patient):
    """
    Update patient's own profile.
    PUT = Update existing data

    REQUEST BODY (only fields to update):
    {
        "phone": "9999999999",
        "address": "New Address"
    }
    """
    data = request.get_json(force=True)

    # Update only fields that were provided
    # We don't want to overwrite everything, just what's sent
    if 'name' in data:
        current_patient.name = data['name']
    if 'phone' in data:
        current_patient.phone = data['phone']
    if 'address' in data:
        current_patient.address = data['address']
    if 'date_of_birth' in data:
        current_patient.date_of_birth = data['date_of_birth']

    # If they want to change password
    if 'new_password' in data and 'old_password' in data:
        if not current_patient.check_password(data['old_password']):
            return jsonify({'error': 'Old password is incorrect'}), 400
        current_patient.set_password(data['new_password'])

    try:
        db.session.commit()  # Save changes to DB
        return jsonify({
            'message': 'Profile updated successfully!',
            'status': 'success',
            'patient': current_patient.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Update failed'}), 500

# ============================================================
# ROUTE 5: GET MY APPOINTMENTS (Protected)
# GET /api/patients/my-appointments
# ============================================================

@patients_bp.route('/my-appointments', methods=['GET'])
@token_required
def my_appointments(current_patient):
    """
    Get all appointments for the logged-in patient.
    Uses the relationship we defined in models (patient.appointments)
    """
    # current_patient.appointments → uses the SQLAlchemy relationship
    # This automatically does: SELECT * FROM appointments WHERE patient_id = ?
    appointments = current_patient.appointments

    return jsonify({
        'status': 'success',
        'count': len(appointments),
        'appointments': [appt.to_dict() for appt in appointments]
        # LIST COMPREHENSION ↑ = short way to loop and convert
        # Same as: [appt.to_dict() for appt in appointments]
        # = create a list by calling to_dict() on each appointment
    }), 200

# ============================================================
# KEY CONCEPTS LEARNED IN THIS FILE:
# 1. Blueprint — organizing routes
# 2. HTTP methods (GET, POST, PUT, DELETE)
# 3. HTTP status codes (200, 201, 400, 401, 404, 409, 500)
# 4. request.get_json() — reading request body
# 5. JWT — token-based authentication
# 6. @token_required decorator — protecting routes
# 7. SQLAlchemy queries (filter_by, first, add, commit, rollback)
# 8. List comprehension [x.to_dict() for x in items]
# 9. .get() for optional fields
# ============================================================
