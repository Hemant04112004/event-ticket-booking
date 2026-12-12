from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class EventCreate(BaseModel):
    event_code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    venue: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    date_time: datetime
    ticket_price: float = Field(..., ge=0)
    seats_available: int = Field(..., ge=0)


class EventUpdate(BaseModel):
    event_code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    venue: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    date_time: datetime
    ticket_price: float = Field(..., ge=0)
    seats_available: int = Field(..., ge=0)


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    date_time: datetime
    ticket_price: float
    seats_available: int

    model_config = ConfigDict(from_attributes=True)
