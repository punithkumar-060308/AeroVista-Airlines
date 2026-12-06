from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PassengerRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)
    password: str = Field(..., min_length=8, max_length=128)


class PassengerLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class PassengerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    passenger_id: int
    name: str
    email: EmailStr
    phone: str | None
    role: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: PassengerResponse
