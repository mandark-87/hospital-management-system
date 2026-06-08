# 🏥 Hospital Appointment Management System

A full-stack web application built using **3-Tier Architecture**.

## Tech Stack
| Layer | Technology |
|---|---|
| Tier 1 — Frontend | HTML5, CSS3, JavaScript (Vanilla) |
| Tier 2 — Backend | Python, Flask, REST API |
| Tier 3 — Database | MySQL, SQLAlchemy ORM |

## Features
- Patient Registration & Login (JWT Auth)
- Browse & Search Doctors by Specialty
- Book Appointments with Time Slot Selection
- View & Cancel Appointments
- Admin Dashboard with Stats
- Responsive Design (Mobile + Desktop)

---

## 🚀 Setup Instructions

### Step 1: Install MySQL
Download from: https://dev.mysql.com/downloads/
- Remember your root password!

### Step 2: Create Database
Open MySQL Workbench or terminal:
```sql
SOURCE hospital-system/database/schema.sql
```

### Step 3: Setup Python Environment
```bash
cd hospital-system/backend

# Create virtual environment (isolates project dependencies)
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Activate it (Mac/Linux)
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

### Step 4: Update Config
Edit `backend/config.py`:
```python
'password': 'your_mysql_password_here',
```

### Step 5: Run Flask Server
```bash
python app.py
```
Server runs at: http://localhost:5000

### Step 6: Open Frontend
- Open `frontend/index.html` in browser
- OR use VS Code Live Server extension (recommended)
- Frontend runs at: http://localhost:5500

---

## 📁 Project Structure
```
hospital-system/
├── frontend/
│   ├── index.html     ← All pages (Single Page App)
│   ├── style.css      ← All styles
│   └── script.js      ← All JavaScript + API calls
├── backend/
│   ├── app.py         ← Flask app entry point
│   ├── config.py      ← Database & app configuration
│   ├── requirements.txt
│   ├── models/
│   │   └── db_models.py  ← SQLAlchemy models (ORM)
│   └── routes/
│       ├── patients.py      ← Patient API endpoints
│       ├── doctors.py       ← Doctor API endpoints
│       └── appointments.py  ← Appointment + Admin endpoints
└── database/
    └── schema.sql     ← MySQL tables + seed data
```

---

## 🔗 API Endpoints

### Patients
| Method | Endpoint | Description |
|---|---|---|
| POST | /api/patients/register | Register new patient |
| POST | /api/patients/login | Login |
| GET | /api/patients/profile | Get profile (auth) |
| PUT | /api/patients/profile | Update profile (auth) |
| GET | /api/patients/my-appointments | My appointments (auth) |

### Doctors
| Method | Endpoint | Description |
|---|---|---|
| GET | /api/doctors/ | Get all doctors |
| GET | /api/doctors/<id> | Get one doctor |
| GET | /api/doctors/specializations | All specialties |
| GET | /api/doctors/<id>/slots?date= | Available slots |

### Appointments
| Method | Endpoint | Description |
|---|---|---|
| POST | /api/appointments/book | Book appointment (auth) |
| PUT | /api/appointments/<id>/cancel | Cancel (auth) |

### Admin
| Method | Endpoint | Description |
|---|---|---|
| GET | /api/admin/dashboard | Stats (admin auth) |
| GET | /api/admin/appointments | All appointments |
| PUT | /api/admin/appointments/<id>/status | Update status |

---

## 🧠 Key Concepts in This Project

1. **3-Tier Architecture** — Separation of concerns
2. **REST API** — Stateless HTTP communication
3. **ORM** — SQLAlchemy maps Python ↔ MySQL
4. **JWT Authentication** — Secure, stateless login
5. **Password Hashing** — bcrypt, never plain text
6. **CRUD Operations** — Create, Read, Update, Delete
7. **Foreign Keys** — Relational database design
8. **CORS** — Frontend-Backend communication
9. **SPA Pattern** — Single Page Application
10. **Responsive Design** — CSS Grid + Media Queries

---

Built with ❤️ for learning | BCA Final Year Project
