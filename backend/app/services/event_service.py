from app.repositories.event_repository import (
    get_all_events as get_all_events_repository,
    get_event_by_id as get_event_by_id_repository,
    get_seats_by_event_id as get_seats_by_event_id_repository
)


def get_all_events():
    return get_all_events_repository()


def get_event_by_id(event_id: int):
    return get_event_by_id_repository(event_id)

def get_seats_by_event_id(event_id: int):
    return get_seats_by_event_id_repository(event_id)