from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.passenger import Passenger
from app.schemas.booking import TicketResponse
from app.services.booking_service import BookingService

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    current_user: Passenger = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TicketResponse:
    return BookingService(db).get_ticket(current_user, ticket_id)
