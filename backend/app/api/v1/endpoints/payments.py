from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.passenger import Passenger
from app.schemas.booking import PaymentResponse, SimulatedPaymentRequest
from app.services.booking_service import BookingService

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("", response_model=PaymentResponse)
def process_payment(
    payload: SimulatedPaymentRequest,
    current_user: Passenger = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaymentResponse:
    return BookingService(db).process_simulated_payment(current_user, payload)
