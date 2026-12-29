from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.schemas.booking import BookingRequest
from app.services.booking_service import create_booking

router = APIRouter()


@router.post("/bookings")
def create_booking_route(booking: BookingRequest):

    result = create_booking(booking)

    return JSONResponse(
        status_code=result["status_code"],
        content=result["body"]
    )