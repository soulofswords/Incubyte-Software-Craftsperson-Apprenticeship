"""Request and response models for the HTTP API."""

from datetime import UTC, datetime

from pydantic import AliasPath, BaseModel, ConfigDict, EmailStr, Field, StrictInt, field_validator


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: float
    seats_available: int


def to_utc_naive(value: datetime) -> datetime:
    """Stores every timestamp as naive UTC so comparisons are consistent in SQLite."""
    if value.tzinfo is not None:
        return value.astimezone(UTC).replace(tzinfo=None)
    return value


class EventCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=50)
    starts_at: datetime
    price: float = Field(ge=0)
    seats_available: int = Field(ge=0)

    @field_validator("starts_at")
    @classmethod
    def _normalise_start(cls, value: datetime) -> datetime:
        return to_utc_naive(value)


class EventUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=200)
    venue: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    starts_at: datetime | None = None
    price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

    @field_validator("*", mode="before")
    @classmethod
    def _reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value

    @field_validator("starts_at")
    @classmethod
    def _normalise_start(cls, value: datetime | None) -> datetime | None:
        return None if value is None else to_utc_naive(value)


class BookingCreate(BaseModel):
    tickets: StrictInt = Field(ge=1)


class SeatsAdd(BaseModel):
    seats: int = Field(ge=1)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str


class BookingHistoryOut(BookingOut):
    event_name: str = Field(validation_alias=AliasPath("event", "name"))
    event_starts_at: datetime = Field(validation_alias=AliasPath("event", "starts_at"))

    @field_validator("event_starts_at")
    @classmethod
    def _attach_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=UTC)
