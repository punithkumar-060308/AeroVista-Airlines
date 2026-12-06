from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    airports,
    auth,
    bookings,
    flights,
    payments,
    tickets,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(airports.router)
api_router.include_router(flights.router)
api_router.include_router(bookings.router)
api_router.include_router(tickets.router)
api_router.include_router(payments.router)
api_router.include_router(admin.router)
