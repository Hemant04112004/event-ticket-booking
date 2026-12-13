from datetime import datetime, timezone
from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User


class BookingService:
    @staticmethod
    def book_tickets(db: Session, user: User, event_id: int, tickets: int) -> Booking:
        if tickets < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ticket count must be at least 1",
            )

        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        if event.date_time <= now_utc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot book tickets for a past event",
            )

        if tickets > event.seats_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Not enough seats available",
            )

        event.seats_available -= tickets
        total_price = round(event.ticket_price * tickets, 2)

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=total_price,
            booked_at=now_utc,
            status="confirmed",
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking

    @staticmethod
    def add_seats(db: Session, event_id: int, seats: int) -> Event:
        if seats < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Seats to add must be at least 1",
            )

        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

        event.seats_available += seats
        db.commit()
        db.refresh(event)
        return event

    @staticmethod
    def get_user_bookings(db: Session, user: User) -> List[Booking]:
        return (
            db.query(Booking)
            .options(joinedload(Booking.event))
            .filter(Booking.user_id == user.id)
            .order_by(Booking.booked_at.desc())
            .all()
        )

    @staticmethod
    def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
        booking = (
            db.query(Booking)
            .options(joinedload(Booking.event))
            .filter(Booking.id == booking_id)
            .first()
        )
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found",
            )

        if booking.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only cancel your own bookings",
            )

        if booking.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking is already cancelled",
            )

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        if booking.event and booking.event.date_time <= now_utc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel a booking after the event has started",
            )

        booking.status = "cancelled"
        if booking.event:
            booking.event.seats_available += booking.tickets

        db.commit()
        db.refresh(booking)
        return booking
