# ============================================================
#  app.py — Main Flask Application Entry Point
#  TIER 2: BACKEND LAYER
# ============================================================

# WHAT IS FLASK?
# Flask is a Python "micro-framework" for building web APIs/servers.
# It listens for HTTP requests (GET, POST, PUT, DELETE) and responds.
#
# WHAT IS AN API?
# API = Application Programming Interface
# It's a set of URLs (endpoints) that our frontend calls to get/send data.
# Example: Frontend calls → http://localhost:5000/api/doctors
#          Backend responds → [{"id":1, "name":"Dr. Ramesh"...}]

# ============================================================
# IMPORTS — bringing in the tools we need
# ============================================================
from flask import Flask, jsonify    # Flask = web framework, jsonify = convert dict to JSON
from flask_sqlalchemy import SQLAlchemy  # ORM for database
from flask_cors import CORS              # Allow frontend to talk to backend
from config import Config                # Our settings file

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.config.from_object(Config)

# Import all route files (we'll create these next)
from routes.patients import patients_bp
from routes.doctors import doctors_bp
from routes.appointments import appointments_bp
from routes.appointments import admin_bp

# Import db from models
from models.db_models import db

# ============================================================
# CREATE THE FLASK APP
# ============================================================

# WHAT IS __name__?
# __name__ is a special Python variable.
# When we run this file directly, __name__ = '__main__'
# It tells Flask where to find our project files.
app = Flask(__name__)

# ============================================================
# LOAD CONFIGURATION
# ============================================================
# Apply all settings from our Config class (config.py)
app.config.from_object(Config)

# ============================================================
# INITIALIZE EXTENSIONS
# ============================================================

# Connect SQLAlchemy to our Flask app
# WHAT IS db.init_app(app)?
# It links our db (from models) with our Flask app.
db.init_app(app)

# Enable CORS (Cross-Origin Resource Sharing)
# This allows our HTML frontend to make requests to this Flask server
# Without this, browser blocks requests between different ports!
CORS(app, origins=Config.CORS_ORIGINS)

# ============================================================
# REGISTER BLUEPRINTS (Route Groups)
# ============================================================

# WHAT IS A BLUEPRINT?
# A Blueprint is a way to organize routes into separate files.
# Instead of putting ALL routes in app.py (messy!),
# we split them:
#   patients.py  → all patient-related routes
#   doctors.py   → all doctor-related routes
#   appointments.py → all appointment routes
#
# url_prefix means all routes in that file start with that path:
# patients_bp with prefix '/api/patients' means:
#   /register → becomes → /api/patients/register

app.register_blueprint(patients_bp,     url_prefix='/api/patients')
app.register_blueprint(doctors_bp,      url_prefix='/api/doctors')
app.register_blueprint(appointments_bp, url_prefix='/api/appointments')
app.register_blueprint(admin_bp,        url_prefix='/api/admin')

# ============================================================
# BASIC TEST ROUTE
# ============================================================

# WHAT IS A ROUTE?
# A route = a URL that our server responds to.
# @app.route('/') means: when someone visits http://localhost:5000/
# run the function below it.
#
# WHAT IS A DECORATOR (@)?
# The @ symbol is a decorator. It "wraps" a function with extra behaviour.
# @app.route('/') tells Flask: "this function handles the / URL"

@app.route('/')
def home():
    """
    Root endpoint — just to confirm server is running.
    jsonify() converts Python dict → JSON response
    """
    return jsonify({
        'message': 'Hospital Management System API is running!',
        'status': 'success',
        'version': '1.0',
        'endpoints': {
            'patients':     '/api/patients',
            'doctors':      '/api/doctors',
            'appointments': '/api/appointments',
            'admin':        '/api/admin'
        }
    })

# ============================================================
# ERROR HANDLERS
# ============================================================

# WHAT ARE ERROR HANDLERS?
# When something goes wrong, Flask returns error pages.
# We customize them to return JSON (since we're building an API).

@app.errorhandler(404)
def not_found(error):
    """Handles 404 — URL not found"""
    return jsonify({
        'error': 'Endpoint not found',
        'status': 404
    }), 404

@app.errorhandler(500)
def server_error(error):
    """Handles 500 — Internal server error"""
    return jsonify({
        'error': 'Internal server error',
        'status': 500
    }), 500

@app.errorhandler(405)
def method_not_allowed(error):
    """Handles 405 — Wrong HTTP method used"""
    return jsonify({
        'error': 'Method not allowed',
        'status': 405
    }), 405

# ============================================================
# RUN THE APP
# ============================================================

# WHAT IS if __name__ == '__main__'?
# This block runs ONLY when we execute this file directly:
#     python app.py
# It does NOT run when this file is imported by another file.
# This is a Python best practice.

if __name__ == '__main__':

    # Create all database tables if they don't exist
    # app.app_context() = gives access to app settings inside this block
    with app.app_context():
        db.create_all()  # Creates tables based on our Model classes
        print("✅ Database tables created successfully!")

    # Run the Flask development server
    # debug=True → auto-restarts on code changes + shows detailed errors
    # host='0.0.0.0' → accessible from any device on network
    # port=5000 → server runs at http://localhost:5000
    print("🏥 Hospital Management System Server Starting...")
    print("📡 API running at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

# ============================================================
# KEY CONCEPTS LEARNED:
# 1. Flask app creation with Flask(__name__)
# 2. app.config.from_object() — loading config
# 3. CORS — why frontend can't talk to backend without it
# 4. Blueprints — organizing routes into files
# 5. @app.route() decorator — defining URL endpoints
# 6. jsonify() — converting Python dict to JSON
# 7. Error handlers (404, 500, 405)
# 8. db.create_all() — auto-create tables from models
# 9. if __name__ == '__main__' — Python entry point
# ============================================================
