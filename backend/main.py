from fastapi import FastAPI
from pydantic import BaseModel

from app.database.connection import get_db_connection
from app.routes.booking_routes import router as booking_router
from app.routes.event_routes import router as event_router


from fastapi import Request
from fastapi.responses import JSONResponse

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from psycopg import OperationalError


# Create FastAPI application
app = FastAPI(
    title="Concurrent Ticket Booking System",
    description="A concurrency-safe ticket reservation backend",
    version="1.0.0"
)


@app.exception_handler(OperationalError)
async def database_connection_exception_handler(
    request: Request,
    exc: OperationalError
):
    logger.exception(
        "Database connection error while processing %s",
        request.url.path
    )

    return JSONResponse(
        status_code=503,
        headers={
            "Retry-After": "5"
        },
        content={
            "success": False,
            "message": "Service temporarily unavailable"
        }
    )

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    logger.exception(
        "Unexpected error occurred while processing %s",
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error"
        }
    )


#Including the API router for booking endpoint
app.include_router(booking_router)
#Including the API router for event endpoint
app.include_router(event_router)
# Request model
class BookingRequest(BaseModel):
    user_id: int
    seat_id: int


# GET endpoint
@app.get("/")
def home():
    return {"message": "Ticket Booking API is running!"}
    

@app.get("/db-check")
def check_database():
    with get_db_connection() as conn:
        result = conn.execute(
            "SELECT current_database();"
        ).fetchone()

    return {
        "message": "Database connected successfully!",
        "database": result[0] if result else None
    }
