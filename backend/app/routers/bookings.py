from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_admin
from app.models.user import User
from app.schemas.booking import BookingCreate, AddSeatsRequest, BookingResponse
from app.schemas.event import EventResponse
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api", tags=["Bookings"])


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: int,
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BookingService.book_tickets(db, current_user, event_id, payload.tickets)


@router.post("/events/{event_id}/add-seats", response_model=EventResponse)
def add_event_seats(
    event_id: int,
    payload: AddSeatsRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    return BookingService.add_seats(db, event_id, payload.seats)


@router.get("/bookings/me", response_model=List[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BookingService.get_user_bookings(db, current_user)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_my_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BookingService.cancel_booking(db, current_user, booking_id)
