from datetime import datetime, timezone
from typing import Optional, List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate


def _to_utc_naive(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


class EventService:
    @staticmethod
    def create_event(db: Session, event_data: EventCreate) -> Event:
        existing = db.query(Event).filter(Event.event_code == event_data.event_code).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Event code '{event_data.event_code}' already exists",
            )

        payload = event_data.model_dump()
        payload["date_time"] = _to_utc_naive(payload["date_time"])

        new_event = Event(**payload)
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
        return new_event

    @staticmethod
    def get_upcoming_events(db: Session) -> List[Event]:
        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        return (
            db.query(Event)
            .filter(Event.date_time > now_utc)
            .order_by(Event.date_time.asc())
            .all()
        )

    @staticmethod
    def search_events(
        db: Session,
        name: Optional[str] = None,
        venue: Optional[str] = None,
        category: Optional[str] = None,
        min_date: Optional[datetime] = None,
        max_date: Optional[datetime] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
    ) -> List[Event]:
        query = db.query(Event)

        if name:
            query = query.filter(Event.name.ilike(f"%{name}%"))
        if venue:
            query = query.filter(Event.venue.ilike(f"%{venue}%"))
        if category:
            query = query.filter(Event.category.ilike(category))
        if min_date:
            query = query.filter(Event.date_time >= _to_utc_naive(min_date))
        if max_date:
            query = query.filter(Event.date_time <= _to_utc_naive(max_date))
        if min_price is not None:
            query = query.filter(Event.ticket_price >= min_price)
        if max_price is not None:
            query = query.filter(Event.ticket_price <= max_price)

        return query.order_by(Event.date_time.asc()).all()

    @staticmethod
    def update_event(db: Session, event_id: int, event_data: EventUpdate) -> Event:
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

        duplicate = (
            db.query(Event)
            .filter(Event.event_code == event_data.event_code, Event.id != event_id)
            .first()
        )
        if duplicate:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Event code '{event_data.event_code}' already exists",
            )

        update_fields = event_data.model_dump()
        update_fields["date_time"] = _to_utc_naive(update_fields["date_time"])

        for key, value in update_fields.items():
            setattr(event, key, value)

        db.commit()
        db.refresh(event)
        return event

    @staticmethod
    def delete_event(db: Session, event_id: int) -> None:
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )
        db.delete(event)
        db.commit()
