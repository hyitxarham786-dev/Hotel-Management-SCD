# 🏨 Booking Confirmation Microservice
**Hotel Management System – SCD OEL**
A standalone Flask REST API microservice for booking confirmations.

---

## 📁 Structure
```
booking_service/
├── app.py                        ← Flask entry point
├── services/
│   ├── booking_service.py        ← Core booking logic
│   └── room_service.py           ← Room availability logic
├── utils/
│   ├── response.py               ← Standardised JSON responses
│   └── validator.py              ← Input validation
├── tests/
│   └── test_booking_service.py   ← 19 unit tests
└── requirements.txt
```

---

## 🚀 Run the Microservice
```bash
pip install flask
python app.py
```
Running at: **http://localhost:5001**

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET  | `/health` | Health check |
| GET  | `/api/rooms/available?check_in=&check_out=` | Available rooms |
| POST | `/api/bookings/confirm` | Confirm a booking |
| GET  | `/api/bookings/<id>` | Get booking status |
| PUT  | `/api/bookings/<id>/cancel` | Cancel a booking |
| GET  | `/api/bookings` | Get all bookings |

---

## 📨 Example Requests

### Confirm a booking
```bash
curl -X POST http://localhost:5001/api/bookings/confirm \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "room_id": 2,
    "check_in": "2025-07-01",
    "check_out": "2025-07-05"
  }'
```

### Check available rooms
```bash
curl "http://localhost:5001/api/rooms/available?check_in=2025-07-01&check_out=2025-07-05"
```

### Cancel a booking
```bash
curl -X PUT http://localhost:5001/api/bookings/1/cancel
```

---

## 🧪 Run Tests
```bash
python -m unittest tests/test_booking_service.py -v
```
