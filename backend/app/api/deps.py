import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import forbidden, unauthorized
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.passenger import Passenger
from app.repositories.passenger_repo import PassengerRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Passenger:
    if credentials is None or not credentials.credentials:
        raise unauthorized("Authentication token is required.")

    try:
        payload = decode_access_token(credentials.credentials)
        sub = payload.get("sub")
        if sub is None:
            raise unauthorized("Invalid authentication token.")
        passenger_id = int(sub)
    except (jwt.PyJWTError, ValueError):
        raise unauthorized("Invalid or expired authentication token.")

    passenger = PassengerRepository(db).get_by_id(passenger_id)
    if passenger is None:
        raise unauthorized("User account no longer exists.")
    return passenger


def require_admin(current_user: Passenger = Depends(get_current_user)) -> Passenger:
    if current_user.role != "ADMIN":
        raise forbidden("Administrator privileges are required.")
    return current_user
