from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.passenger import Passenger


class PassengerRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, passenger_id: int) -> Passenger | None:
        return self.db.scalar(
            select(Passenger).where(Passenger.passenger_id == passenger_id)
        )

    def get_by_email(self, email: str) -> Passenger | None:
        return self.db.scalar(
            select(Passenger).where(Passenger.email == email.lower())
        )

    def create(self, passenger: Passenger) -> Passenger:
        self.db.add(passenger)
        self.db.flush()
        return passenger
