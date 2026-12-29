from app.database.connection import get_db_connection


def get_all_events():
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT event_id, event_name, event_date, venue
            FROM events
            ORDER BY event_id;
            """
        ).fetchall()

    events = []

    for row in rows:
        events.append({
            "event_id": row[0],
            "event_name": row[1],
            "event_date": row[2],
            "venue": row[3]
        })

    return events


def get_event_by_id(event_id: int):
    with get_db_connection() as conn:
        row = conn.execute(
            """
            SELECT event_id, event_name, event_date, venue
            FROM events
            WHERE event_id = %s;
            """,
            (event_id,)
        ).fetchone()

    if row is None:
        return None

    return {
        "event_id": row[0],
        "event_name": row[1],
        "event_date": row[2],
        "venue": row[3]
    }

def get_seats_by_event_id(event_id: int):
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT seat_id, seat_number, is_available
            FROM seats
            WHERE event_id = %s
            ORDER BY seat_id;
            """,
            (event_id,)
        ).fetchall()

    seats = []

    for row in rows:
        seats.append({
            "seat_id": row[0],
            "seat_number": row[1],
            "is_available": row[2]
        })

    return seats