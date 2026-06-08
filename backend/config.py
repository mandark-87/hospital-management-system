# ============================================================
#  config.py — Application Configuration
#  TIER 2: BACKEND LAYER (Python Flask)
# ============================================================

# WHAT IS config.py?
# This file stores all settings/configuration for our app.
# Instead of hardcoding values everywhere, we keep them here.
# This is a BEST PRACTICE in every real-world project.

# WHY SEPARATE CONFIG?
# Imagine changing your database password.
# Without config.py → you'd change it in 20 files (risky!)
# With config.py    → change it in ONE place ✅

import os  # os = operating system module, lets us read environment variables

# ============================================================
# DATABASE CONFIGURATION
# ============================================================

# WHAT IS A CONNECTION STRING?
# It tells Python HOW to connect to MySQL:
# Format: mysql+pymysql://username:password@host:port/database_name

DB_CONFIG = {
    'host':     'sql12.freesqldatabase.com',
    'user':     'sql12829731',
    'password': 'Mandark@8747',  # from step 1
    'database': 'sql12829731',
    'port':      3306
}

# Full connection string for SQLAlchemy (Python ORM)
DATABASE_URL = (
    f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)

# ============================================================
# FLASK APP CONFIGURATION
# ============================================================

class Config:
    """
    WHAT IS A CLASS?
    A class is like a blueprint. Here it's a blueprint for our app settings.
    We'll use this class inside app.py
    """

    # SECRET_KEY: Used to encrypt session data (login sessions, cookies)
    # NEVER share this key publicly (use environment variable in real projects)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hospital-secret-key-2024'

    # SQLAlchemy settings
    SQLALCHEMY_DATABASE_URI = DATABASE_URL

    # This disables a warning we don't need
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT (JSON Web Token) secret — used for login authentication
    # WHAT IS JWT?
    # When user logs in, we give them a TOKEN (like a temporary ID card)
    # They send this token with every request to prove they're logged in
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET') or 'jwt-secret-hospital'

    # How long login session lasts (in seconds)
    # 86400 seconds = 24 hours
    JWT_EXPIRY = 86400

    # CORS: Allows our frontend (HTML) to talk to our backend (Flask)
    # WHAT IS CORS?
    # Browsers block requests between different origins (ports) by default.
    # Our frontend runs on port 5500, backend on port 5000 → CORS allows this.
    CORS_ORIGINS = ['http://localhost:5500', 'http://127.0.0.1:5500']

# ============================================================
# KEY CONCEPTS LEARNED:
# 1. config.py = centralized settings (best practice)
# 2. Dictionary (DB_CONFIG) to group related values
# 3. Python Class for configuration
# 4. os.environ.get() for environment variables (security)
# 5. What SECRET_KEY, JWT, CORS mean
# ============================================================
