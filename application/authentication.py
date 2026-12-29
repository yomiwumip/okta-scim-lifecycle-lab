import hmac
import os
from functools import wraps
from flask import jsonify, request

def require_bearer_token(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        expected = os.getenv("SCIM_TOKEN", "")
        supplied = request.headers.get("Authorization", "")

        if not expected:
            return jsonify({"detail": "Server authentication is not configured"}), 500

        valid = hmac.compare_digest(
            supplied,
            f"Bearer {expected}"
        )

        if not valid:
            return jsonify({
                "schemas": ["urn:ietf:params:scim:api:messages:2.0:Error"],
                "status": "401",
                "detail": "A valid bearer token is required"
            }), 401

        return function(*args, **kwargs)

    return wrapper
