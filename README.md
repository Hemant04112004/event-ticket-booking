# Event Ticket Booking System

A full-stack Event Ticket Booking System built using Test-Driven Development (TDD) principles. The application provides role-based access control (Users and Admins), seat inventory management, event search and filtering, and booking lifecycle management.

---

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic, PyJWT, Passlib (bcrypt)
- **Database:** SQLite (persistent file-based storage); SQLAlchemy can also be configured for other supported databases
- **Backend Testing:** Pytest, HTTPX, Pytest-Cov
- **Frontend:** React 19, Vite, Tailwind CSS v4, React Router, Axios, Lucide React

---

## Features & Business Rules Implemented

### Authentication & Authorization

- User registration and login (`POST /api/auth/register`, `POST /api/auth/login`) with JWT token authentication.
- Event creation, modification, deletion, and seat additions are restricted to admin users.
- Registration currently accepts an `is_admin` flag to simplify local evaluation.

### Event Management & Discovery

- **Unique event codes:** Duplicate `event_code` values are rejected during creation and updates.
- **Search & filtering:** Search events by name, venue, category, date range, and price range (`GET /api/events/search`).
- **Inventory management:** Admins can add seats (`POST /api/events/{event_id}/add-seats`).

### Ticket Booking & Cancellation

- Rejects bookings for past events, invalid ticket counts, and quantities exceeding available seats.
- Booking confirmation deducts seats; cancellation restores them.
- Only the booking owner can cancel, and only before the event starts. Repeated cancellations are rejected.

---

## Local Setup & Installation

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Git

Run backend and frontend commands from separate terminals.

### Backend

```powershell
Set-Location backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

On macOS/Linux, activate the virtual environment with `source venv/bin/activate`.

The API is available at `http://localhost:8000`; interactive Swagger documentation is at `http://localhost:8000/docs`.

Set a unique, secure `SECRET_KEY` in `backend/.env` before using the application outside local development.

### Frontend

```powershell
Set-Location frontend
npm install
Copy-Item .env.example .env
npm run dev
```

The frontend is available at `http://localhost:5173`.

---

## Test Report

The backend tests cover authentication, event management, and booking behavior. Run them from the `backend` directory:

```powershell
.\venv\Scripts\python.exe -m pytest -v --cov=app
```

Verified locally with Python 3.14.3 and pytest 9.2.0:

```text
collected 15 items

tests/test_auth.py::test_register_user_success PASSED
tests/test_auth.py::test_register_duplicate_email_fails PASSED
tests/test_auth.py::test_login_success_returns_jwt PASSED
tests/test_auth.py::test_login_invalid_password_fails PASSED
tests/test_bookings.py::test_user_can_book_tickets_and_reduces_seats PASSED
tests/test_bookings.py::test_book_invalid_ticket_counts_rejected PASSED
tests/test_bookings.py::test_cannot_book_past_event PASSED
tests/test_bookings.py::test_admin_can_add_seats_regular_user_cannot PASSED
tests/test_bookings.py::test_user_can_view_and_cancel_own_booking_only_once PASSED
tests/test_events.py::test_admin_can_create_event PASSED
tests/test_events.py::test_regular_user_cannot_create_event PASSED
tests/test_events.py::test_duplicate_event_code_rejected PASSED
tests/test_events.py::test_list_upcoming_events_excludes_past PASSED
tests/test_events.py::test_search_events_by_category_and_price PASSED
tests/test_events.py::test_admin_can_update_and_delete_event PASSED

=============================== tests coverage ================================
Name                              Stmts   Miss  Cover
-----------------------------------------------------
app\__init__.py                       0      0   100%
app\core\__init__.py                  0      0   100%
app\core\database.py                 15      4    73%
app\core\dependencies.py             23      3    87%
app\core\security.py                 17      0   100%
app\main.py                          14      1    93%
app\models\__init__.py                0      0   100%
app\models\booking.py                14      0   100%
app\models\event.py                  12      0   100%
app\models\user.py                    9      0   100%
app\routers\__init__.py               0      0   100%
app\routers\auth.py                  12      0   100%
app\routers\bookings.py              22      0   100%
app\routers\events.py                25      0   100%
app\schemas\__init__.py               0      0   100%
app\schemas\booking.py               11      0   100%
app\schemas\event.py                 18      0   100%
app\schemas\user.py                   8      0   100%
app\services\__init__.py              0      0   100%
app\services\auth_service.py         23      0   100%
app\services\booking_service.py      59      6    90%
app\services\event_service.py        67      9    87%
-----------------------------------------------------
TOTAL                               349     23    93%
======================= 15 passed, 1 warning in 11.28s ========================
```

The warning is a Starlette deprecation notice about using HTTPX with `starlette.testclient`.

---

## Application Screenshots

| Login | Register |
| :---: | :---: |
| ![Login](frontend/docs/screenshots/login.png) | ![Register](frontend/docs/screenshots/register.png) |

| Events Dashboard | Search & Category Filter |
| :---: | :---: |
| ![Dashboard](frontend/docs/screenshots/dashboard.png) | ![Filter](frontend/docs/screenshots/dashboard_filter.png) |

| Admin Event Management |
| :---: |
| ![Admin Dashboard](frontend/docs/screenshots/admin_dashboard.png) |

---

## AI Usage

Gemini was used for step-by-step TDD planning, initial test-suite drafts, backend service design, and React/Tailwind scaffolding. GitHub Copilot was used for inline suggestions and implementation refinements in VS Code. Generated code and test suggestions were reviewed and verified against the project tests.

While commiting the code i also has some issues so i used github copilot but i am not able to export the AI conversation (still i upload the full AI conversation in prompts)
