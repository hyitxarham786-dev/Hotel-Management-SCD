"""
Validator utility — validates incoming request payloads.
Single Responsibility: validation logic isolated from route handlers.
"""

from datetime import date


def validate_booking_payload(data: dict | None) -> str | None:
    """
    Validate booking confirmation payload.
    Returns error message string if invalid, None if valid.
    """
    if not data:
        return "Request body is required (JSON)"

    required = ["customer_id", "room_id", "check_in", "check_out"]
    for field in required:
        if field not in data:
            return f"Missing required field: '{field}'"

    # Type checks
    if not isinstance(data["customer_id"], int) or data["customer_id"] <= 0:
        return "customer_id must be a positive integer"

    if not isinstance(data["room_id"], int) or data["room_id"] <= 0:
        return "room_id must be a positive integer"

    # Date format checks
    try:
        ci = date.fromisoformat(data["check_in"])
    except ValueError:
        return "check_in must be a valid date (YYYY-MM-DD)"

    try:
        co = date.fromisoformat(data["check_out"])
    except ValueError:
        return "check_out must be a valid date (YYYY-MM-DD)"

    if co <= ci:
        return "check_out must be after check_in"

    if ci < date.today():
        return "check_in cannot be in the past"

    return None   # All good
