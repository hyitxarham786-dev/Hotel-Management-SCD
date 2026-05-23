"""
Booking Confirmation Microservice
===================================
A standalone REST API microservice that handles:
- Booking confirmation
- Booking cancellation
- Booking status check
- Room availability check

Run:  python app.py
Base URL: http://localhost:5001
"""

from flask import Flask, jsonify, request
from services.booking_service import BookingConfirmationService
from services.room_service     import RoomAvailabilityService
from utils.response            import success_response, error_response
from utils.validator           import validate_booking_payload

app = Flask(__name__)

booking_svc = BookingConfirmationService()
room_svc    = RoomAvailabilityService()


# ══════════════════════════════════════════════════════════
#  HEALTH CHECK
# ══════════════════════════════════════════════════════════

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint — used by load balancers / Docker."""
    return success_response({"status": "ok", "service": "booking-confirmation-microservice"})


# ══════════════════════════════════════════════════════════
#  ROOM AVAILABILITY
# ══════════════════════════════════════════════════════════

@app.route("/api/rooms/available", methods=["GET"])
def get_available_rooms():
    """
    GET /api/rooms/available?check_in=2025-06-01&check_out=2025-06-05
    Returns list of available rooms for the given date range.
    """
    check_in  = request.args.get("check_in")
    check_out = request.args.get("check_out")

    if not check_in or not check_out:
        return error_response("check_in and check_out query params are required", 400)

    rooms = room_svc.get_available_rooms(check_in, check_out)
    return success_response({
        "available_rooms": rooms,
        "count": len(rooms),
        "check_in":  check_in,
        "check_out": check_out,
    })


# ══════════════════════════════════════════════════════════
#  BOOKING CONFIRMATION
# ══════════════════════════════════════════════════════════

@app.route("/api/bookings/confirm", methods=["POST"])
def confirm_booking():
    """
    POST /api/bookings/confirm
    Body (JSON):
    {
        "customer_id": 1,
        "room_id":     2,
        "check_in":    "2025-06-01",
        "check_out":   "2025-06-05"
    }
    """
    data = request.get_json()

    # Validate payload
    error = validate_booking_payload(data)
    if error:
        return error_response(error, 400)

    result = booking_svc.confirm_booking(
        customer_id = data["customer_id"],
        room_id     = data["room_id"],
        check_in    = data["check_in"],
        check_out   = data["check_out"],
    )

    if result["success"]:
        return success_response(result, 201)
    return error_response(result["message"], 409)


# ══════════════════════════════════════════════════════════
#  BOOKING STATUS
# ══════════════════════════════════════════════════════════

@app.route("/api/bookings/<int:booking_id>", methods=["GET"])
def get_booking_status(booking_id):
    """
    GET /api/bookings/5
    Returns current status of a booking.
    """
    result = booking_svc.get_booking(booking_id)
    if result:
        return success_response(result)
    return error_response(f"Booking {booking_id} not found", 404)


# ══════════════════════════════════════════════════════════
#  BOOKING CANCELLATION
# ══════════════════════════════════════════════════════════

@app.route("/api/bookings/<int:booking_id>/cancel", methods=["PUT"])
def cancel_booking(booking_id):
    """
    PUT /api/bookings/5/cancel
    Cancels a confirmed booking and frees the room.
    """
    result = booking_svc.cancel_booking(booking_id)
    if result["success"]:
        return success_response(result)
    return error_response(result["message"], 404)


# ══════════════════════════════════════════════════════════
#  ALL BOOKINGS
# ══════════════════════════════════════════════════════════

@app.route("/api/bookings", methods=["GET"])
def get_all_bookings():
    """
    GET /api/bookings
    Returns all bookings in the system.
    """
    bookings = booking_svc.get_all_bookings()
    return success_response({"bookings": bookings, "total": len(bookings)})


# ══════════════════════════════════════════════════════════
#  ERROR HANDLERS
# ══════════════════════════════════════════════════════════

@app.errorhandler(404)
def not_found(e):
    return error_response("Endpoint not found", 404)

@app.errorhandler(405)
def method_not_allowed(e):
    return error_response("Method not allowed", 405)

@app.errorhandler(500)
def internal_error(e):
    return error_response("Internal server error", 500)


if __name__ == "__main__":
    print("=" * 50)
    print("  Booking Confirmation Microservice")
    print("  Running on http://localhost:5001")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5001, debug=True)
