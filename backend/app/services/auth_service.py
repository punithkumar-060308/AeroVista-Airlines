from sqlalchemy.orm import Session

from app.core.exceptions import conflict, unauthorized
from app.core.security import create_access_token, hash_password, verify_password
from app.models.passenger import Passenger
from app.repositories.passenger_repo import PassengerRepository
from app.schemas.auth import PassengerLogin, PassengerRegister, PassengerResponse, TokenResponse


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = PassengerRepository(db)

    def register(self, payload: PassengerRegister) -> TokenResponse:
        normalized_email = payload.email.lower().strip()
        if self.repo.get_by_email(normalized_email) is not None:
            raise conflict("EMAIL_EXISTS", "An account with this email already exists.")

        passenger = Passenger(
            name=payload.name.strip(),
            email=normalized_email,
            phone=payload.phone.strip() if payload.phone else None,
            password_hash=hash_password(payload.password),
            role="PASSENGER",  # Never trust client-supplied roles
        )
        self.repo.create(passenger)
        self.db.commit()
        self.db.refresh(passenger)

        token = create_access_token(subject=passenger.passenger_id, role=passenger.role)
        return TokenResponse(
            access_token=token,
            user=PassengerResponse.model_validate(passenger),
        )

    def login(self, payload: PassengerLogin) -> TokenResponse:
        normalized_email = payload.email.lower().strip()
        passenger = self.repo.get_by_email(normalized_email)
        if passenger is None or not verify_password(payload.password, passenger.password_hash):
            raise unauthorized("Invalid email or password.")

        token = create_access_token(subject=passenger.passenger_id, role=passenger.role)
        return TokenResponse(
            access_token=token,
            user=PassengerResponse.model_validate(passenger),
        )
