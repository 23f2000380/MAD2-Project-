# 🏔️ Trekking Management Application (TMA)

A full-stack web application for managing trekking operations, bookings, staff, and trekker profiles.

---

## 📁 Project Structure

```
MAD2 Project/
│
├── backend/                    # Flask REST API
│   ├── app.py                  # Main Flask application (entry point)
│   ├── config.py               # Configuration (DB, JWT, Cache, Celery)
│   ├── extensions.py           # Flask extensions (db, jwt, cache, celery)
│   ├── requirements.txt        # Python dependencies
│   │
│   ├── models/                 # Database Models (SQLAlchemy)
│   │   ├── user.py             # User model (Admin, Staff, Trekker)
│   │   ├── trek.py             # Trek model
│   │   ├── booking.py          # Booking model
│   │   ├── staff_profile.py    # Staff profile model
│   │   └── notification.py     # Notification model
│   │
│   ├── routes/                 # API Blueprint Routes
│   │   ├── auth.py             # /api/auth/* (login, register, refresh)
│   │   ├── admin.py            # /api/admin/* (manage users, treks, reports)
│   │   ├── staff.py            # /api/staff/* (assigned treks, update status)
│   │   └── trekker.py          # /api/trekker/* (browse, book, cancel)
│   │
│   ├── tasks/                  # Celery Background Tasks
│   │   └── celery_worker.py    # Daily reminders, monthly reports
│   │
│   ├── utils/                  # Utilities
│   │   └── helpers.py          # Helper functions
│   │
│   └── database/               # SQLite Database Files (auto-created)
│       └── database.sqlite3    # Main app database
│
├── frontend/                   # Vue.js 3 SPA (Vue CLI)
│   ├── index.html              # HTML entry point
│   ├── package.json            # Node.js dependencies
│   │
│   ├── src/                    # Vue Source Code
│   │   ├── main.js             # Vue app entry point
│   │   ├── App.vue             # Root component
│   │   ├── style.css           # Global styles
│   │   │
│   │   ├── router/             # Vue Router (SPA routing)
│   │   ├── store/              # Vue reactive state management
│   │   ├── services/           # Axios API service layer
│   │   ├── components/         # Reusable Vue components
│   │   └── views/              # Page-level Vue components
│   │       ├── Login.vue       # Login page
│   │       ├── Register.vue    # Registration page
│   │       ├── AdminDashboard.vue
│   │       ├── StaffDashboard.vue
│   │       └── TrekkerDashboard.vue
│   │
│   └── dist/                   # Production build output (auto-generated)
│
└── venv/                       # Python virtual environment
```

---

## 🚀 How to Run

### Step 1 — Build the Frontend
```powershell
cd frontend
npm install
npm run build
```

### Step 2 — Run the Backend (serves both API + Frontend)
```powershell
cd backend
..\venv\Scripts\Activate.ps1
python app.py
```

### Step 3 — Open Browser
Navigate to: **http://127.0.0.1:5000/**

---

## 🔐 Default Login Credentials

| Role    | Email              | Password |
|---------|--------------------|----------|
| Admin   | admin@tma.com      | pass123  |
| Staff   | staff@tma.com      | pass123  |
| Trekker | trekker@tma.com    | pass123  |

---

## 🛠️ Tech Stack

| Layer     | Technology            |
|-----------|-----------------------|
| Backend   | Flask (Python)        |
| Database  | SQLite (SQLAlchemy)   |
| Auth      | Flask-JWT-Extended    |
| Cache     | Redis                 |
| Tasks     | Celery + Redis        |
| Frontend  | Vue.js 3 + Vue CLI    |
| State     | Vue reactive store    |
| HTTP      | Axios                 |

---

## 📋 Features

### Admin
- Manage Users (view, activate/blacklist, search)
- Manage Treks (create, edit, delete, assign staff)
- View all Bookings
- Generate Monthly Reports (manual or scheduled)
- View Staff Profiles

### Staff
- View assigned treks
- Update trek status
- View trekker bookings for their treks

### Trekker
- Browse available treks
- Book treks (subject to slot availability)
- Cancel bookings
- View booking history
- Receive notifications (daily reminders)
