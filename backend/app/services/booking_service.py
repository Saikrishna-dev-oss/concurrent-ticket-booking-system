import hashlib
import json

from app.schemas.booking import BookingRequest
from app.repositories.booking_repository import create_booking as create_booking_repository
from app.repositories.booking_repository import cancel_booking as cancel_booking_repository
from app.repositories.booking_repository import get_user_bookings as get_user_bookings_repository
from app.repositories.booking_repository import get_booking_by_id as get_booking_by_id_repository

def create_booking(booking: BookingRequest):
    """
    Handles the business logic for creating a booking.
    """

    # Step 1: Build a consistent representation of the request
    request_data = {
        "user_id": booking.user_id,
        "seat_id": booking.seat_id
    }
  
    # Step 2: Convert the request into deterministic JSON
    canonical_request = json.dumps(
        request_data,
        sort_keys=True,
        separators=(",", ":")
    )

    # Step 3: Generate SHA-256 request hash
    request_hash = hashlib.sha256(
        canonical_request.encode("utf-8")
    ).hexdigest()

    # Step 4: Call the repository
    result = create_booking_repository(
        user_id=booking.user_id,
        seat_id=booking.seat_id,
        idempotency_key=booking.idempotency_key,
        request_hash=request_hash
    )

    return result

def cancel_booking(booking_id: int):

    result = cancel_booking_repository(booking_id)

    if result == "Cancellation successful":
        return {
            "status_code": 200,
            "body": {
                "success": True,
                "message": "Cancellation successful"
            }
        }

    elif result == "Booking not found":
        return {
            "status_code": 404,
            "body": {
                "success": False,
                "message": "Booking not found"
            }
        }

    elif result == "Booking is not active":
        return {
            "status_code": 409,
            "body": {
                "success": False,
                "message": "Booking is not active"
            }
        }

    raise RuntimeError("Unexpected cancellation result")

def get_user_bookings(user_id: int):
    bookings = get_user_bookings_repository(user_id)

    if bookings is None:
        return {
            "status_code": 404,
            "body": {
                "success": False,
                "message": "User not found"
            }
        }

    return {
        "status_code": 200,
        "body": {
            "user_id": user_id,
            "bookings": bookings
        }
    }

def get_booking_by_id(booking_id: int):
    booking = get_booking_by_id_repository(booking_id)

    if booking is None:
        return {
            "status_code": 404,
            "body": {
                "success": False,
                "message": "Booking not found"
            }
        }

    return {
        "status_code": 200,
        "body": booking
    }