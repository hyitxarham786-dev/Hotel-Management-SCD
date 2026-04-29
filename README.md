# 🏨 Hotel Booking & Room Management System
**Course:** SEC6402 – Software Construction & Development (SCD)  
**OEL Project** | Python + Tkinter + MySQL

---

## 📁 Project Structure

```
hotel_app/
├── app/
│   ├── main.py                  # Entry point
│   ├── views/
│   │   ├── login.py             # Login/Auth UI
│   │   ├── dashboard.py         # Main dashboard with all panels
│   │   └── billing.py           # Billing & Payments UI
│   ├── models/
│   │   ├── room.py              # Room CRUD
│   │   ├── customer.py          # Customer CRUD
│   │   ├── booking.py           # Booking CRUD
│   │   ├── billing.py           # Billing CRUD
│   │   └── feedback.py          # Feedback CRUD
│   ├── services/
│   │   └── auth.py              # Authentication service
│   └── utils/
│       ├── db.py                # MySQL connection + schema init
│       └── style.py             # UI colour palette & helpers
├── tests/
│   ├── test_views/
│   │   ├── test_login.py        # Login validation tests
│   │   ├── test_dashboard.py    # Room model tests
│   │   └── test_billing.py      # Booking model tests
│   └── test_services/
│       └── test_auth.py         # Auth service tests
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure MySQL
Edit `app/utils/db.py` and set your MySQL password:
```python
DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "YOUR_PASSWORD_HERE",   # ← change this
    "database": "hotel_db",
}
```

### 3. Run the application
```bash
cd hotel_app
python -m app.main
```

Default login credentials:
- **Username:** `admin`
- **Password:** `admin123`

---

## 🧪 Run Unit Tests
```bash
cd hotel_app
python -m pytest tests/ -v
```

---

## ✅ Features Implemented

| UI Panel             | Description                                    |
|----------------------|------------------------------------------------|
| 🔐 Login             | Username/password auth with role support       |
| 🛏 Room Management   | Add, Edit, Delete, View rooms + status tracking|
| 👤 Customer Mgmt     | Full CRUD + search by name/email/phone         |
| 📅 Booking Mgmt      | Create bookings with auto total calculation    |
| 🏁 Check-In/Out      | One-click check-in and check-out               |
| 💳 Billing           | Generate bills, extras, discounts, payment mode|
| ⭐ Feedback          | Customer ratings (1-5 stars) + comments        |
| 📊 Reports           | Revenue summary cards + full booking history   |

---

## 🔧 Core Requirements Met

| Requirement            | Implementation                                       |
|------------------------|------------------------------------------------------|
| ✅ Refactoring          | Models separated from services; helper functions extracted |
| ✅ Clean Code           | SRP followed; meaningful names; no magic numbers    |
| ✅ Unit Testing         | 20+ tests using `unittest` + `mock`                 |
| ✅ Version Control      | GitHub-ready; use branches `main` / `feature/*`     |
| ✅ MySQL Database       | `hotel_db` with 6 related tables + FK constraints   |
| ✅ CRUD Operations      | Full Create, Read, Update, Delete on all entities   |

---

## 🗄️ Database Schema

```
users       → login accounts (admin / receptionist)
rooms       → hotel rooms with type, price, status
customers   → guest profiles
bookings    → room reservations (FK → customers, rooms)
billing     → payment records (FK → bookings)
feedback    → customer reviews (FK → customers, bookings)
```

---

## 🐙 GitHub Setup

```bash
git init
git add .
git commit -m "Initial commit – Hotel Management System"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/hotel-management.git
git push -u origin main

# Add collaborator
# Go to repo → Settings → Collaborators → Add: shah7008
```

Work on feature branches:
```bash
git checkout -b feature/room-management
git checkout -b feature/billing
```
