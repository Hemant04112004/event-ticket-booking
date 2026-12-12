from fastapi import FastAPI
from app.core.database import Base, engine
from app.routers import auth

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Event Ticket Booking System")
app.include_router(auth.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
