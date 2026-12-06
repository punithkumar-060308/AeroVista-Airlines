from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.passenger import Passenger
from app.schemas.booking import (
    BookingCancelRequest,
    BookingCreate,
    BookingResponse,
    PnrStatusResponse,
)
from app.services.booking_service import BookingService

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    current_user: Passenger = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    return BookingService(db).create_booking(current_user, payload)


@router.get("", response_model=list[BookingResponse])
def list_my_bookings(
    current_user: Passenger = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[BookingResponse]:
    return BookingService(db).list_my_bookings(current_user)


@router.get("/pnr/{pnr}", response_model=PnrStatusResponse)
def check_pnr_status(pnr: str, db: Session = Depends(get_db)) -> PnrStatusResponse:
    return BookingService(db).get_pnr_status(pnr)


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    current_user: Passenger = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    return BookingService(db).get_booking(current_user, booking_id)


@router.get("/{booking_id}/eticket.pdf")
def download_eticket_pdf(
    booking_id: int,
    current_user: Passenger = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    pnr, pdf_bytes = BookingService(db).generate_eticket_pdf(current_user, booking_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="eticket-{pnr}.pdf"'},
    )


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    payload: BookingCancelRequest,
    current_user: Passenger = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> BookingResponse:
    return BookingService(db).cancel_booking(current_user, booking_id, payload)
