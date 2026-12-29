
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