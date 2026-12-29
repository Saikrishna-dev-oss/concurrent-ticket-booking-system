from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.schemas.booking import BookingRequest
from app.services.booking_service import (create_booking, cancel_booking)

router = APIRouter()

# Booking creation route
@router.post("/bookings")
def create_booking_route(booking: BookingRequest):

    result = create_booking(booking)

    return JSONResponse(
        status_code=result["status_code"],
        content=result["body"]
    )

# Booking cancellation route
@router.post("/bookings/{booking_id}/cancel")
def cancel_booking_route(booking_id: int):

    result = cancel_booking(booking_id)

    return JSONResponse(
        status_code=result["status_code"],
        content=result["body"]
    )