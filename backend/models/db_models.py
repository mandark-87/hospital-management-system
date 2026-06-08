# ============================================================
#  models/db_models.py — Database Models (ORM)
#  TIER 2: BACKEND LAYER
# ============================================================

# WHAT IS AN ORM? (Object Relational Mapping)
# Instead of writing raw SQL like:
#     "SELECT * FROM patients WHERE id = 5"
# We use Python objects like:
#     Patient.query.get(5)
#
# SQLAlchemy is Python's most popular ORM.
# It CONVERTS Python classes ↔ Database tables automatically.

# WHAT IS AN IMPORT?
# We bring in tools from installed libraries
from flask_sqlalchemy import SQLAlchemy  # ORM tool
from datetime import datetime             # For timestamps
import bcrypt                             # For password hashing

# Create the SQLAlchemy instance
# We'll connect this to our Flask app in app.py
db = SQLAlchemy()

# ============================================================
# MODEL 1: Patient
# This Python class = patients table in MySQL
# Each attribute = a column in the table
# ============================================================

class Patient(db.Model):
    """
    WHAT IS A CLASS?
    A class is a blueprint. Patient class = blueprint for patient records.
    db.Model means this class is a database table.
    """

    # Tell SQLAlchemy which table this maps to
    __tablename__ = 'patients'

    # COLUMNS (same as what we defined in schema.sql)
    # db.Column() = defines a column with type and constraints
    id            = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(100), unique=True, nullable=False)
    phone         = db.Column(db.String(15), nullable=False)
    password      = db.Column(db.String(255), nullable=False)
    gender        = db.Column(db.Enum('Male', 'Female', 'Other'), nullable=False)
    date_of_birth = db.Column(db.Date)
    address       = db.Column(db.Text)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    # RELATIONSHIP: One patient can have MANY appointments
    # backref='patient' lets us do: appointment.patient (to get patient info)
    # lazy=True = only load appointments when we specifically ask for them
    appointments = db.relationship('Appointment', backref='patient', lazy=True)

    # --------------------------------------------------------
    # METHOD: set_password
    # WHAT IS A METHOD? A function inside a class.
    # This method hashes the password before saving.
    # --------------------------------------------------------
    def set_password(self, plain_password):
        """
        WHY HASH PASSWORDS?
        Never store plain text passwords. If database is hacked,
        hashed passwords are useless to hackers.

        bcrypt takes "mypassword123" → "$2b$12$randomhash..."
        It's a ONE-WAY process (can't reverse it)
        """
        # encode() converts string to bytes (bcrypt needs bytes)
        # decode() converts bytes back to string for storing
        self.password = bcrypt.hashpw(
            plain_password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, plain_password):
        """
        Verify if entered password matches stored hash.
        Returns True if correct, False if wrong.
        """
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            self.password.encode('utf-8')
        )

    def to_dict(self):
        """
        WHAT IS to_dict()?
        Converts Patient object → Python dictionary → JSON (for API response)
        We NEVER send password in response (security!)
        """
        return {
            'id':            self.id,
            'name':          self.name,
            'email':         self.email,
            'phone':         self.phone,
            'gender':        self.gender,
            'date_of_birth': str(self.date_of_birth) if self.date_of_birth else None,
            'address':       self.address,
            'created_at':    str(self.created_at)
        }

    # __repr__ = how this object prints (useful for debugging)
    def __repr__(self):
        return f'<Patient {self.name}>'


# ============================================================
# MODEL 2: Doctor
# ============================================================
class Doctor(db.Model):
    __tablename__ = 'doctors'

    id              = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name            = db.Column(db.String(100), nullable=False)
    specialization  = db.Column(db.String(100), nullable=False)
    phone           = db.Column(db.String(15))
    email           = db.Column(db.String(100), unique=True)
    available_days  = db.Column(db.String(100))
    fee             = db.Column(db.Numeric(10, 2), default=500.00)
    is_active       = db.Column(db.Boolean, default=True)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

    # One doctor → many appointments
    appointments = db.relationship('Appointment', backref='doctor', lazy=True)

    def to_dict(self):
        return {
            'id':             self.id,
            'name':           self.name,
            'specialization': self.specialization,
            'phone':          self.phone,
            'email':          self.email,
            'available_days': self.available_days,
            'fee':            float(self.fee),
            'is_active':      self.is_active
        }

    def __repr__(self):
        return f'<Doctor {self.name} - {self.specialization}>'


# ============================================================
# MODEL 3: Appointment
# The JUNCTION TABLE — connects Patient + Doctor
# ============================================================
class Appointment(db.Model):
    __tablename__ = 'appointments'

    id               = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # FOREIGN KEYS: link to other tables
    # db.ForeignKey('patients.id') = this column points to id in patients table
    patient_id       = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id        = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)

    appointment_date = db.Column(db.Date, nullable=False)
    time_slot        = db.Column(db.String(20), nullable=False)
    status           = db.Column(
                           db.Enum('Pending', 'Confirmed', 'Cancelled', 'Completed'),
                           default='Pending'
                       )
    symptoms         = db.Column(db.Text)
    prescription     = db.Column(db.Text)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id':               self.id,
            'patient_id':       self.patient_id,
            'patient_name':     self.patient.name if self.patient else None,
            'doctor_id':        self.doctor_id,
            'doctor_name':      self.doctor.name if self.doctor else None,
            'specialization':   self.doctor.specialization if self.doctor else None,
            'appointment_date': str(self.appointment_date),
            'time_slot':        self.time_slot,
            'status':           self.status,
            'symptoms':         self.symptoms,
            'prescription':     self.prescription,
            'created_at':       str(self.created_at)
        }

    def __repr__(self):
        return f'<Appointment Patient:{self.patient_id} Doctor:{self.doctor_id} Date:{self.appointment_date}>'


# ============================================================
# MODEL 4: Admin
# ============================================================
class Admin(db.Model):
    __tablename__ = 'admin'

    id         = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username   = db.Column(db.String(50), unique=True, nullable=False)
    password   = db.Column(db.String(255), nullable=False)
    email      = db.Column(db.String(100), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, plain_password):
        self.password = bcrypt.hashpw(
            plain_password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, plain_password):
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            self.password.encode('utf-8')
        )

    def __repr__(self):
        return f'<Admin {self.username}>'

# ============================================================
# KEY CONCEPTS LEARNED:
# 1. ORM = Python class ↔ Database table
# 2. db.Column() with types and constraints
# 3. Relationships (one-to-many) with backref
# 4. Password hashing with bcrypt (security)
# 5. to_dict() for converting objects → JSON
# 6. Foreign Keys in ORM
# 7. __repr__ for debugging
# ============================================================
