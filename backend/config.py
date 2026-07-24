import os

class Config:
    # Flask Secret Key
    SECRET_KEY = os.getenv("SECRET_KEY", "hospital-secret-key")

    # Database URL
    DATABASE_URL = os.getenv("DATABASE_URL")

    if DATABASE_URL:
        # Some cloud providers use "mysql://" instead of "mysql+pymysql://"
        if DATABASE_URL.startswith("mysql://"):
            DATABASE_URL = DATABASE_URL.replace(
                "mysql://",
                "mysql+pymysql://",
                1
            )
    else:
        # Local Development Database
        DATABASE_URL = (
            "mysql+pymysql://root:Hospital@123@localhost:3306/hospital_db"
        )

    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-secret-key")
    JWT_EXPIRY = 86400

    # CORS
    CORS_ORIGINS = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5500,http://127.0.0.1:5500"
    ).split(",")