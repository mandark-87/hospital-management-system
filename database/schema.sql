-- ============================================================
--  HOSPITAL APPOINTMENT MANAGEMENT SYSTEM - DATABASE SCHEMA
--  TIER 3: DATABASE LAYER
--  Tool: MySQL
-- ============================================================

-- WHAT IS A DATABASE?
-- A database is like an Excel file with multiple sheets (called TABLES).
-- Each table stores a specific type of data (patients, doctors, etc.)
-- Tables are connected to each other using FOREIGN KEYS (relationships).

-- STEP 1: Create and use our database
CREATE DATABASE IF NOT EXISTS hospital_db;
USE hospital_db;

-- ============================================================
-- TABLE 1: patients
-- Stores all patient registration details
-- ============================================================

-- WHAT IS A TABLE?
-- A table = rows and columns, just like Excel.
-- Each column has a DATA TYPE (INT, VARCHAR, DATE, etc.)
-- Each row = one record (one patient here)

CREATE TABLE IF NOT EXISTS patients (
    -- PRIMARY KEY = unique ID for every row (like an Aadhar number)
    -- AUTO_INCREMENT = MySQL automatically increases it (1, 2, 3...)
    id INT PRIMARY KEY AUTO_INCREMENT,

    -- VARCHAR(100) = text up to 100 characters
    name VARCHAR(100) NOT NULL,         -- NOT NULL = this field is required

    -- UNIQUE = no two patients can have same email
    email VARCHAR(100) NOT NULL UNIQUE,

    phone VARCHAR(15) NOT NULL,

    -- We store HASHED password (never plain text - security rule!)
    password VARCHAR(255) NOT NULL,

    -- gender can only be one of these 3 values (ENUM = fixed choices)
    gender ENUM('Male', 'Female', 'Other') NOT NULL,

    date_of_birth DATE,                 -- Format: YYYY-MM-DD

    address TEXT,                       -- TEXT = long text, no limit

    -- TIMESTAMP = auto records when this row was created
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 2: doctors
-- Stores all doctor information
-- ============================================================
CREATE TABLE IF NOT EXISTS doctors (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,

    -- Doctor's specialty (e.g., Cardiology, Neurology)
    specialization VARCHAR(100) NOT NULL,

    -- Phone number for contact
    phone VARCHAR(15),

    email VARCHAR(100) UNIQUE,

    -- Which days doctor is available (e.g., "Mon,Wed,Fri")
    available_days VARCHAR(100),

    -- Consultation fee in rupees
    fee DECIMAL(10, 2) DEFAULT 500.00,  -- DECIMAL = for money (accurate)

    -- Is the doctor currently active in the hospital?
    is_active BOOLEAN DEFAULT TRUE,     -- TRUE/FALSE value

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 3: appointments
-- Core table - links patients with doctors
-- This is where RELATIONSHIPS (FOREIGN KEYS) are used
-- ============================================================

-- WHAT IS A FOREIGN KEY?
-- It's a column that points to the PRIMARY KEY of another table.
-- Like saying: "This appointment BELONGS TO patient #5 and doctor #2"
-- It keeps data consistent (you can't book with a doctor that doesn't exist)

CREATE TABLE IF NOT EXISTS appointments (
    id INT PRIMARY KEY AUTO_INCREMENT,

    -- FOREIGN KEY: links to patients table
    patient_id INT NOT NULL,

    -- FOREIGN KEY: links to doctors table
    doctor_id INT NOT NULL,

    appointment_date DATE NOT NULL,

    -- Time slot chosen (e.g., "10:00 AM", "02:30 PM")
    time_slot VARCHAR(20) NOT NULL,

    -- Current status of the appointment
    -- ENUM limits values to only these 4 options
    status ENUM('Pending', 'Confirmed', 'Cancelled', 'Completed') DEFAULT 'Pending',

    -- Any notes from patient (e.g., "fever since 3 days")
    symptoms TEXT,

    -- Doctor's notes after appointment
    prescription TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- DEFINING THE FOREIGN KEY RELATIONSHIPS
    -- ON DELETE CASCADE = if patient is deleted, their appointments also delete
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 4: admin
-- Admin login details (hospital management)
-- ============================================================
CREATE TABLE IF NOT EXISTS admin (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,       -- hashed password
    email VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- SAMPLE DATA (SEED DATA)
-- This is fake data to TEST our system
-- In real projects, we always add seed data for testing
-- ============================================================

-- Insert sample doctors
INSERT INTO doctors (name, specialization, phone, email, available_days, fee) VALUES
('Dr. Ramesh Kumar',    'Cardiologist',     '9876543210', 'ramesh@hospital.com', 'Mon,Wed,Fri', 800.00),
('Dr. Priya Sharma',    'Neurologist',      '9876543211', 'priya@hospital.com',  'Tue,Thu,Sat', 900.00),
('Dr. Arjun Mehta',     'Orthopedic',       '9876543212', 'arjun@hospital.com',  'Mon,Tue,Wed', 700.00),
('Dr. Sunita Patil',    'Gynecologist',     '9876543213', 'sunita@hospital.com', 'Wed,Thu,Fri', 750.00),
('Dr. Vikram Joshi',    'General Physician','9876543214', 'vikram@hospital.com', 'Mon,Tue,Thu,Fri', 500.00);

-- Insert default admin (password: admin123 - will be hashed in Python)
INSERT INTO admin (username, password, email) VALUES
('admin', 'HASH_THIS_IN_PYTHON', 'admin@hospital.com');

-- ============================================================
-- USEFUL QUERIES (for understanding relationships)
-- ============================================================

-- See all tables created:
-- SHOW TABLES;

-- See structure of a table:
-- DESCRIBE appointments;

-- Get all appointments WITH patient and doctor names (JOIN):
-- SELECT
--     a.id,
--     p.name AS patient_name,
--     d.name AS doctor_name,
--     d.specialization,
--     a.appointment_date,
--     a.time_slot,
--     a.status
-- FROM appointments a
-- JOIN patients p ON a.patient_id = p.id
-- JOIN doctors d ON a.doctor_id = d.id;

-- ============================================================
-- KEY CONCEPTS LEARNED IN THIS FILE:
-- 1. CREATE DATABASE / USE
-- 2. CREATE TABLE with data types (INT, VARCHAR, DATE, TEXT, ENUM, BOOLEAN, DECIMAL, TIMESTAMP)
-- 3. PRIMARY KEY + AUTO_INCREMENT
-- 4. NOT NULL, UNIQUE, DEFAULT constraints
-- 5. FOREIGN KEY relationships (3-table linking)
-- 6. ON DELETE CASCADE
-- 7. INSERT INTO (seed data)
-- 8. JOIN queries (preview)
-- ============================================================
SELECT * from patients where gender="female";