from fastapi import FastAPI
from app.core.database import Base, engine
from app.models import user, event  # noqa: F401
from app.routers import auth, events

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Event Ticket Booking System")
app.include_router(auth.router)
app.include_router(events.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
