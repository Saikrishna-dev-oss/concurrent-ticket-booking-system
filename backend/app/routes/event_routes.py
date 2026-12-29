from fastapi import APIRouter, HTTPException

from app.services.event_service import (
    get_all_events,
    get_event_by_id,
    get_seats_by_event_id
)

router = APIRouter()


@router.get("/events")
def get_events():
    events = get_all_events()

    return {
        "events": events
    }


@router.get("/events/{event_id}")
def get_event(event_id: int):

    event = get_event_by_id(event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return {
        "event": event
    }

@router.get("/events/{event_id}/seats")
def get_event_seats(event_id: int):

    event = get_event_by_id(event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    seats = get_seats_by_event_id(event_id)

    return {
        "event_id": event_id,
        "seats": seats
    }