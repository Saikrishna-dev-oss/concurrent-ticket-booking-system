
from app.database.connection import get_db_connection


def create_booking(
    user_id: int,
    seat_id: int,
    idempotency_key: str,
    request_hash: str
):
    with get_db_connection() as conn:

        # Step 1: Verify that the user exists.
        # FOR KEY SHARE protects the user row until this transaction ends.
        user_result = conn.execute(
            """
            SELECT user_id
            FROM users
            WHERE user_id = %s
            FOR KEY SHARE;
            """,
            (user_id,)
        ).fetchone()

        if user_result is None:
            return {
                "status_code": 404,
                "body": {
                    "message": "User not found",
                    "success": False
                }
            }
                # Step 2: Verify that the seat exists.
        seat_result = conn.execute(
            """
            SELECT seat_id
            FROM seats
            WHERE seat_id = %s
            FOR KEY SHARE;
            """,
            (seat_id,)
        ).fetchone()

        if seat_result is None:
            return {
                "status_code": 404,
                "body": {
                    "message": "Seat not found",
                    "success": False
                }
            }

        # Step 3: Call the PostgreSQL booking function.
        result = conn.execute(
            """
            SELECT book_seat_idempotent(
                %s, %s, %s, %s
            );
            """,
            (
                user_id,
                seat_id,
                idempotency_key,
                request_hash
            )
        ).fetchone()

        if result is None or result[0] is None:
            raise RuntimeError(
                "Booking function returned no response"
            )

        response_body = result[0]

        # Step 4: Determine the HTTP status code.
        if "status_code" in response_body:
            status_code = response_body["status_code"]

        else:
            status_result = conn.execute(
                """
                SELECT response_status_code
                FROM idempotency_records
                WHERE user_id = %s
                  AND idempotency_key = %s;
                """,
                (user_id, idempotency_key)
            ).fetchone()

            if status_result is None:
                raise RuntimeError(
                    "Booking status was not stored"
                )

            status_code = status_result[0]

        return {
            "status_code": status_code,
            "body": response_body
        }

def cancel_booking(booking_id: int):

    with get_db_connection() as conn:

        result = conn.execute(
            """
            SELECT cancel_booking(%s);
            """,
            (booking_id,)
        ).fetchone()

        if result is None:
            raise RuntimeError(
                "Cancellation function returned no response"
            )

        return result[0]

def get_user_bookings(user_id: int):
    with get_db_connection() as conn:

        user = conn.execute(
            """
            SELECT user_id
            FROM users
            WHERE user_id = %s;
            """,
            (user_id,)
        ).fetchone()

        if user is None:
            return None

        result = conn.execute(
            """
            SELECT
                b.booking_id,
                b.user_id,
                u.name AS user_name,
                e.event_id,
                e.event_name,
                e.event_date,
                e.venue,
                s.seat_id,
                s.seat_number,
                b.booking_time,
                b.status
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN seats s ON b.seat_id = s.seat_id
            JOIN events e ON s.event_id = e.event_id
            WHERE b.user_id = %s
            ORDER BY b.booking_time DESC;
            """,
            (user_id,)
        ).fetchall()

        bookings = []

        for row in result:
            bookings.append({
                "booking_id": row[0],
                "user_id": row[1],
                "user_name": row[2],
                "event_id": row[3],
                "event_name": row[4],
                "event_date": row[5].isoformat(),
                "venue": row[6],
                "seat_id": row[7],
                "seat_number": row[8],
                "booking_time": row[9].isoformat(),
                "status": row[10]
            })

        return bookings

def get_booking_by_id(booking_id: int):
    with get_db_connection() as conn:
        result = conn.execute(
            """
            SELECT
                b.booking_id,
                b.user_id,
                u.name AS user_name,
                e.event_id,
                e.event_name,
                e.event_date,
                e.venue,
                s.seat_id,
                s.seat_number,
                b.booking_time,
                b.status
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            JOIN seats s ON b.seat_id = s.seat_id
            JOIN events e ON s.event_id = e.event_id
            WHERE b.booking_id = %s;
            """,
            (booking_id,)
        ).fetchone()

        if result is None:
            return None

        return {
            "booking_id": result[0],
            "user_id": result[1],
            "user_name": result[2],
            "event_id": result[3],
            "event_name": result[4],
            "event_date": result[5].isoformat(),
            "venue": result[6],
            "seat_id": result[7],
            "seat_number": result[8],
            "booking_time": result[9].isoformat(),
            "status": result[10]
        }