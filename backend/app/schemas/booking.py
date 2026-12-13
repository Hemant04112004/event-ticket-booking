from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.event import EventResponse


class BookingCreate(BaseModel):
    tickets: int = Field(..., ge=1)


class AddSeatsRequest(BaseModel):
    seats: int = Field(..., ge=1)


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: Optional[EventResponse] = None

    model_config = ConfigDict(from_attributes=True)
