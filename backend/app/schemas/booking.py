from pydantic import BaseModel, Field


class BookingRequest(BaseModel):
    user_id: int = Field(gt=0)
    seat_id: int = Field(gt=0)
    idempotency_key: str = Field(
        min_length=1,
        max_length=100
    )