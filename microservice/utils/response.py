"""
Response utility — standardised JSON responses for all endpoints.
Clean Code: one place to change response format for the whole service.
"""

from flask import jsonify


def success_response(data: dict, status_code: int = 200):
    return jsonify({"success": True,  "data": data}), status_code


def error_response(message: str, status_code: int = 400):
    return jsonify({"success": False, "error": message}), status_code
