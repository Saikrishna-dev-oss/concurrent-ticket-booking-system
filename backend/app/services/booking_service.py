import hashlib
import json

from app.schemas.booking import BookingRequest
from app.repositories.booking_repository import create_booking as create_booking_repository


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

