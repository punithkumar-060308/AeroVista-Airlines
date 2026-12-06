# Airline Reservation System --- Implementation Plan

## 1. Purpose and technology decisions

This document defines the implementation contract for the Airline
Reservation System: architecture, repository structure, database
responsibilities, backend modules, frontend modules, API design,
workflows, security, testing, and deployment.

**Selected stack** - Database: **MySQL 8.x** - Backend: **Python 3.11+
and FastAPI** - ORM and migrations: **SQLAlchemy 2.x and Alembic** -
Frontend: **React with Vite** - API communication: REST/JSON over
HTTP(S) - Validation: Pydantic - API documentation: FastAPI
OpenAPI/Swagger - Backend server: Uvicorn - Frontend routing: React
Router - HTTP client: Axios or Fetch - Testing: Pytest/HTTPX for
backend; Vitest/React Testing Library for frontend

The React application must never connect directly to MySQL. All data
access must pass through FastAPI.

## 2. Product scope and roles

### Passenger

-   Register, log in, and view their profile.
-   Search flights by origin, destination, travel date, and passenger
    count.
-   View flight details, fares, and seat availability.
-   Select available seats and create a booking.
-   Receive a booking reference and ticket details.
-   View their booking history and booking details.
-   Cancel an eligible booking under the documented cancellation policy.

### Administrator

-   Access protected admin functionality.
-   Manage airlines, airports, aircraft, flights, schedules, fares, and
    seat inventory as required by the ER diagram.
-   View bookings and operational information.
-   Update flight status or cancel a flight when authorized.

Backend role and ownership checks are mandatory. Hiding admin pages in
React is not security.

### Payment scope

If no payment gateway is part of the project, implement a clearly
labelled **simulated payment** flow. Never collect or store real card
numbers, CVVs, or banking credentials for a simulation. If a real
gateway is later added, payment verification must happen server-side.

## 3. Architecture

``` text
React + Vite
  Pages / Components / Forms / API client
                 |
                 | HTTPS + JSON REST API
                 v
FastAPI
  Routers -> Pydantic Schemas -> Services -> Repositories
                                      |
                                      v
                                SQLAlchemy ORM
                                      |
                                      v
                                  MySQL 8
  Tables / Relationships / Constraints / Indexes / Transactions
```

### Request lifecycle

1.  React collects input and performs basic form validation.
2.  React calls a versioned FastAPI endpoint.
3.  FastAPI validates the request with Pydantic.
4.  Dependencies authenticate the user and enforce role/ownership rules.
5.  A service applies the business workflow.
6.  A repository uses SQLAlchemy to access MySQL.
7.  FastAPI returns a documented JSON response.
8.  React renders the result, loading state, or error.

### Separation-of-concerns rules

-   Routers handle HTTP concerns, not complex business logic.
-   Schemas define request and response contracts.
-   Services implement business rules and coordinate transactions.
-   Repositories contain database queries.
-   Models map database tables.
-   React components do not contain SQL or authoritative booking rules.
-   The backend, not the browser, calculates fares and confirms seat
    availability.
-   Use transactions for booking, payment-state updates, and
    cancellation.

## 4. Repository structure

Use a single root repository with independent backend, frontend, and
database documentation directories.

``` text
airline-reservation-system/
├── README.md
├── IMPLEMENTATION.md
├── .gitignore
├── .env.example
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   ├── views.sql
│   ├── procedures.sql
│   ├── triggers.sql
│   └── README.md
├── backend/
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── .env.example
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── logging.py
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── api/
│   │   │   ├── deps.py
│   │   │   └── v1/
│   │   │       ├── router.py
│   │   │       └── endpoints/
│   │   └── utils/
│   └── tests/
│       ├── conftest.py
│       ├── test_auth.py
│       ├── test_flights.py
│       ├── test_seats.py
│       ├── test_bookings.py
│       └── test_cancellations.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── app/router.jsx
        ├── api/
        ├── components/
        ├── context/
        ├── hooks/
        ├── pages/
        ├── styles/
        └── utils/
```

Suggested backend modules: - `models/`: `airline.py`, `airport.py`,
`aircraft.py`, `flight.py`, `passenger.py`, `seat.py`, `flight_seat.py`,
`booking.py`, `ticket.py`, `payment.py`, `cancellation.py` (only where
those entities exist in the approved ERD). - `schemas/`: request and
response Pydantic models grouped by feature. - `repositories/`:
passenger, airport, flight, seat, booking, payment repositories. -
`services/`: auth, flight, seat, booking, payment, cancellation
services. - `api/v1/endpoints/`: auth, passengers, airports, flights,
seats, bookings, tickets, admin endpoints.

Suggested frontend pages: - `HomePage`, `LoginPage`, `RegisterPage`,
`FlightSearchPage`, `FlightDetailsPage`, `SeatSelectionPage`,
`BookingConfirmationPage`, `MyBookingsPage`, `BookingDetailsPage`,
`AdminDashboardPage`, `NotFoundPage`.

Suggested frontend components: - `Navbar`, `ProtectedRoute`,
`SearchForm`, `FlightCard`, `SeatMap`, `BookingSummary`, `LoadingState`,
reusable form controls.

**ERD authority:** The folder tree and model names are a suggested
baseline. The final approved ER diagram determines the actual entities,
attributes, keys, and relationships. If the ERD differs, update the SQL
schema, ORM models, schemas, services, API contracts, and UI
consistently. Do not add or remove entities merely to fit this example.

## 5. MySQL database implementation

### 5.1 Create the database

Example local setup:

``` sql
CREATE DATABASE airline_reservation
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'airline_app'@'localhost'
  IDENTIFIED BY 'replace_with_a_strong_password';

GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES
ON airline_reservation.* TO 'airline_app'@'localhost';

FLUSH PRIVILEGES;
```

Use a separate least-privilege account in production. Keep credentials
out of Git. Migration privileges can be separated from runtime
privileges.

### 5.2 Baseline entities to verify against the ERD

  -------------------------------------------------------------------------
  Entity                  Purpose                 Example attributes
  ----------------------- ----------------------- -------------------------
  Airline                 Airline operator        airline_id, name, code

  Airport                 Airport information     airport_id, name,
                                                  IATA_code, city, country

  Aircraft                Aircraft operated       aircraft_id, airline_id,
                                                  model, registration_no

  Flight                  Scheduled flight        flight_id, airline_id,
                                                  aircraft_id,
                                                  origin_airport_id,
                                                  destination_airport_id,
                                                  departure_time,
                                                  arrival_time, base_fare,
                                                  status

  Passenger               User/passenger profile  passenger_id, name,
                                                  email, phone,
                                                  password_hash, role

  Seat                    Physical seat on        seat_id, aircraft_id,
                          aircraft                seat_number, cabin_class

  FlightSeat              Seat inventory for a    flight_seat_id,
                          flight                  flight_id, seat_id,
                                                  status, fare

  Booking                 Reservation header      booking_id, passenger_id,
                                                  booking_reference,
                                                  booking_date,
                                                  total_amount, status

  Ticket                  Issued ticket           ticket_id, booking_id,
                                                  flight_id,
                                                  flight_seat_id,
                                                  ticket_number

  Payment                 Payment attempt/result  payment_id, booking_id,
                                                  amount, payment_method,
                                                  payment_status,
                                                  transaction_reference

  Cancellation            Cancellation/refund     cancellation_id,
                          record                  booking_id,
                                                  cancellation_date,
                                                  reason, refund_amount,
                                                  status
  -------------------------------------------------------------------------

This is the previously discussed 11-entity baseline, not a claim that it
exactly matches the final ERD. Confirm cardinalities and any extra
entities before implementation.

### 5.3 Database design requirements

-   Every entity has a primary key.
-   Every relationship is represented by a foreign key.
-   Use `NOT NULL` for mandatory columns and `UNIQUE` for values that
    cannot repeat.
-   Use `DECIMAL(p,2)` for fares, amounts, and refunds; never
    floating-point types for money.
-   Use appropriate `DATE`/`DATETIME` types and document timezone
    handling.
-   Use InnoDB for foreign keys and transactions.
-   Index foreign keys and frequently searched fields.
-   Use documented status values and allowed state transitions.
-   Do not cascade-delete historical bookings, tickets, payments, or
    cancellations.
-   Add constraints for important invariants wherever supported.
-   Use consistent names for tables, columns, constraints, and indexes.

### 5.4 Flight-seat inventory model

A physical seat belongs to an aircraft, but availability belongs to a
particular flight. Therefore, do not store flight availability only on
the physical `Seat` row. Use a flight-specific inventory relation such
as `FlightSeat`, with: - `flight_id` foreign key. - `seat_id` foreign
key. - `status`. - Flight-specific `fare`, if required. - Unique
constraint on `(flight_id, seat_id)`.

A possible lifecycle is:

``` text
AVAILABLE -> HELD -> BOOKED
                 \-> AVAILABLE (expired hold)
BOOKED -> AVAILABLE (valid cancellation, if policy permits)
```

If temporary holds are out of scope, simplify the lifecycle but retain
database concurrency protection during booking. The React seat colour is
never the source of truth.

### 5.5 Required DBMS features

Implement the features required by the course rubric and document how to
demonstrate each one.

**Constraints:** primary keys, foreign keys, unique, not-null, and check
constraints where supported.

**Indexes:** flight search fields (origin, destination, departure time),
frequently joined foreign keys, booking references, ticket numbers. Use
`EXPLAIN` to review important queries and avoid redundant indexes.

**Views:** examples include available seats per flight, flight schedule
with airport names, passenger booking summary, and
booking/ticket/payment summary.

**Stored procedures:** examples include a flight availability query or
booking summary operation, if procedures are required by the rubric.

**Triggers:** use only for clearly defined database-side rules or audit
requirements. Avoid hiding the whole booking workflow in triggers or
duplicating application logic.

**Transactions:** booking and cancellation must be atomic. If one
required write fails, roll back all related writes.

Choose one source of truth for schema evolution. If Alembic migrations
manage the schema, keep SQL scripts as documented exports/reference
scripts rather than allowing them to drift.

## 6. FastAPI backend implementation

### 6.1 Configuration

Example `backend/.env.example`:

``` env
APP_NAME=Airline Reservation System
APP_ENV=development
API_V1_PREFIX=/api/v1
DATABASE_URL=mysql+pymysql://airline_app:replace_me@localhost:3306/airline_reservation
JWT_SECRET_KEY=replace_with_a_long_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FRONTEND_ORIGIN=http://localhost:5173
```

Never commit `.env`. Use environment variables or a secrets manager for
deployment.

### 6.2 Database session

Use one SQLAlchemy engine and a session factory. Provide one session per
request and close it reliably.

``` python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

Do not create a new engine inside each endpoint. Use SQLAlchemy 2.x
patterns consistently.

### 6.3 Model, schema, repository, service, router

-   **Model:** SQLAlchemy mapping to a MySQL table.
-   **Schema:** Pydantic request/response contract.
-   **Repository:** SQLAlchemy queries and persistence.
-   **Service:** business rules and workflow orchestration.
-   **Router:** HTTP endpoint, dependencies, status code, and response.

Do not put SQL directly in route handlers. Do not expose ORM objects as
public API contracts without response schemas.

Create separate schemas for create, update, and response operations, for
example `PassengerCreate`, `PassengerLogin`, `PassengerResponse`,
`FlightSearchRequest`, `FlightResponse`, `SeatResponse`,
`BookingCreate`, `BookingResponse`, and `CancellationResponse`.

Do not accept sensitive or server-calculated fields from the client:
`password_hash`, `role`, `total_amount`, booking status, or passenger
identity for an authenticated user's booking. Obtain identity from the
verified token and calculate totals on the server.

### 6.4 Authentication and authorization

1.  Validate registration input and check email uniqueness.
2.  Hash passwords with Argon2 or bcrypt.
3.  Store only the hash, never the original password.
4.  Verify the hash at login.
5.  Issue a signed, short-lived JWT access token.
6.  Implement reusable dependencies for current user and required role.
7.  Check ownership on every passenger-specific booking/ticket endpoint.
8.  Check admin role on every admin endpoint.

Never trust a passenger ID in the request body as proof of identity. For
production, assess refresh-token rotation, secure cookie storage, CSRF
protection when cookies are used, rate limiting, account recovery, and
audit logging.

### 6.5 REST API contract

Use `/api/v1` as the versioned prefix.

  -------------------------------------------------------------------------------------------
  Method            Endpoint                              Access            Purpose
  ----------------- ------------------------------------- ----------------- -----------------
  POST              `/auth/register`                      Public            Register
                                                                            passenger

  POST              `/auth/login`                         Public            Login and issue
                                                                            token

  GET               `/auth/me`                            Passenger         Current profile

  GET               `/airports`                           Public            List/search
                                                                            airports

  GET               `/flights`                            Public            Search flights

  GET               `/flights/{flight_id}`                Public            Flight details

  GET               `/flights/{flight_id}/seats`          Public            Flight seat
                                                                            inventory

  POST              `/bookings`                           Passenger         Create booking

  GET               `/bookings`                           Passenger         Current user's
                                                                            bookings

  GET               `/bookings/{booking_id}`              Owner/Admin       Booking details

  POST              `/bookings/{booking_id}/cancel`       Owner/Admin       Cancel eligible
                                                                            booking

  GET               `/tickets/{ticket_id}`                Owner/Admin       Ticket details

  POST              `/payments`                           Passenger         Start/confirm
                                                                            documented
                                                                            payment flow

  GET               `/admin/flights`                      Admin             List flights

  POST              `/admin/flights`                      Admin             Create flight

  PATCH             `/admin/flights/{flight_id}`          Admin             Update flight

  PATCH             `/admin/flights/{flight_id}/status`   Admin             Change flight
                                                                            status

  POST              `/admin/flights/{flight_id}/seats`    Admin             Manage flight
                                                                            inventory
  -------------------------------------------------------------------------------------------

Define exact request parameters, JSON bodies, response fields,
validation rules, and error cases in the API documentation. The table is
the proposed endpoint surface; adjust it to the final ERD and scope.

### 6.6 Flight search

Search inputs should include origin, destination, travel date, passenger
count, and optional cabin class/sort order. Validate that: - Origin and
destination differ. - Date is valid and meets the booking policy. -
Passenger count is positive and within the configured limit. - Flight is
active and has not departed. - Availability is calculated from MySQL
inventory.

Return flight ID/number, airline, origin/destination details,
departure/arrival times, duration, fare, and available seat count. Never
hard-code availability in React.

### 6.7 Transactional booking workflow

Booking must prevent two users from reserving the same seat.

1.  Authenticate the passenger.
2.  Validate flight and requested seat identifiers.
3.  Begin a database transaction.
4.  Lock relevant flight-seat rows using a suitable locking query such
    as `SELECT ... FOR UPDATE`.
5.  Verify each seat belongs to the selected flight.
6.  Verify each requested seat is still available.
7.  Calculate the total fare on the backend.
8.  Create the booking record.
9.  Create ticket records according to the ERD.
10. Update the flight-seat inventory state.
11. Create the payment record/attempt according to the selected payment
    design.
12. Commit only after all required operations succeed.
13. Return booking reference and booking summary.

If any step fails, roll back. Use row locks and/or atomic conditional
updates plus unique constraints. Handle conflicts with `409 Conflict`
and ask the user to refresh availability.

Payment must be explicit: - For an academic demo, record a simulated
payment result and label it as simulated. - For a real gateway, verify
the provider result server-side before marking a booking paid/confirmed.
Never trust a frontend-only success flag.

### 6.8 Cancellation workflow

1.  Authenticate user and retrieve booking.
2.  Verify booking ownership or admin permission.
3.  Check booking state and cancellation deadline.
4.  Calculate refund under the documented policy.
5.  Start a transaction.
6.  Update booking/ticket states as required.
7.  Release seat inventory only if the policy allows it.
8.  Create cancellation/refund records.
9.  Commit and return updated booking status.

Preserve historical records; do not physically delete completed
reservation/payment history.

### 6.9 Error handling

Use a consistent response shape:

``` json
{
  "detail": {
    "code": "SEAT_UNAVAILABLE",
    "message": "One or more selected seats are no longer available."
  }
}
```

Suggested status codes: - `200`: successful read/update. - `201`:
created. - `204`: successful no-content operation. - `400`: invalid
business operation. - `401`: missing/invalid authentication. - `403`:
authenticated but forbidden. - `404`: resource missing or not visible. -
`409`: duplicate or state/concurrency conflict. - `422`: request
validation failure. - `500`: unexpected server error.

Never return stack traces, SQL, secrets, or tokens to clients.

## 7. React frontend implementation

### 7.1 Routes/pages

  Route                                Page              Access
  ------------------------------------ ----------------- -----------
  `/`                                  Home/search       Public
  `/login`                             Login             Public
  `/register`                          Registration      Public
  `/flights`                           Search results    Public
  `/flights/:flightId`                 Flight details    Public
  `/flights/:flightId/seats`           Seat selection    Passenger
  `/booking/:bookingId/confirmation`   Confirmation      Owner
  `/my-bookings`                       Booking history   Passenger
  `/my-bookings/:bookingId`            Booking details   Owner
  `/admin`                             Admin dashboard   Admin

Use React Router. UI route protection is for user experience only;
FastAPI must enforce the actual permissions.

### 7.2 Component responsibilities

-   `Navbar`: navigation and signed-in state.
-   `SearchForm`: origin, destination, date, passenger count.
-   `FlightCard`: flight details and fare.
-   `SeatMap`: available/selected/unavailable seat states.
-   `BookingSummary`: selected flight and backend-calculated amount.
-   `ProtectedRoute`: UI redirect for unauthenticated/unauthorized
    users.
-   `AuthContext`: current user and authentication state.
-   `LoadingState`: reusable loading display.

Put HTTP calls in `src/api/` modules rather than scattering requests
across components. Keep pages focused on composition and state
orchestration.

### 7.3 API client and environment

Example `frontend/.env.example`:

``` env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Only public configuration belongs in `VITE_` variables. Never expose
database credentials or JWT signing secrets in frontend variables.

Configure one Axios/Fetch client with base URL, JSON handling,
authorization behavior, and common error handling. Clear authentication
state on logout/expired credentials. Do not store secrets in local
storage.

### 7.4 UI and state rules

-   Validate obvious input errors before submitting; backend validation
    remains authoritative.
-   Prevent duplicate form submission while a request is pending.
-   Provide loading, empty, success, and error states.
-   Refresh seat inventory before booking.
-   Handle `409 Conflict` by refreshing seats and asking the passenger
    to select again.
-   Show confirmation only after the backend confirms booking creation.
-   Display currency and dates consistently.
-   Provide text status labels in addition to seat colours for
    accessibility.
-   Do not calculate authoritative fare or availability in the browser.

## 8. Local development setup

### Prerequisites

Install Python 3.11+, Node.js LTS/npm, MySQL 8.x, Git, and an editor.

### Backend setup

``` bash
cd backend
python -m venv .venv
```

Activate:

``` powershell
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
```

``` bash
# macOS/Linux
source .venv/bin/activate
```

Install dependencies:

``` bash
pip install -r requirements.txt
```

Create `backend/.env` from `.env.example`, set the MySQL URL and a
strong JWT secret, then run migrations:

``` bash
alembic upgrade head
```

Load development seed data using the documented seed script or SQL file.
Ensure seed operations are safe for development and never run
destructive seed logic against production.

Start API:

``` bash
uvicorn app.main:app --reload
```

Local API URLs: - API: `http://localhost:8000` - Swagger UI:
`http://localhost:8000/docs` - ReDoc: `http://localhost:8000/redoc`

### Frontend setup

``` bash
cd frontend
npm install
```

Create `frontend/.env` from `.env.example`, then:

``` bash
npm run dev
```

Vite normally serves the app at `http://localhost:5173`.

### Startup order

1.  Start MySQL.
2.  Confirm database exists and migrations are applied.
3.  Start FastAPI.
4.  Check `/docs` and the health endpoint.
5.  Start React.
6.  Test registration, login, flight search, seat selection, booking,
    history, and cancellation.

Configure FastAPI CORS for the exact frontend origin. Avoid wildcard
origins with credentialed requests.

## 9. Testing strategy

### Database

-   Primary/foreign key and unique constraint tests.
-   Invalid reference rejection.
-   Index and important query checks.
-   View/procedure/trigger tests where implemented.
-   Transaction rollback.
-   Concurrent attempts to reserve the same seat.

### Backend

Use Pytest and HTTPX with a separate test database. Test: -
Registration, duplicate email, login, invalid password. - Protected
routes and admin role checks. - Flight search validation and results. -
Seat availability. - Successful booking and unavailable seat
rejection. - Seat belonging to a different flight. - Passenger cannot
access another passenger's booking. - Successful and invalid
cancellation. - Payment simulation success/failure. - Rollback after an
injected failure. - Concurrent booking conflict.

### Frontend

Use Vitest and React Testing Library. Test: - Registration/login form
validation. - Search results and empty results. - Seat selection and
unavailable seats. - Loading and error states. - Confirmation only after
API success. - Cancellation interaction. - Protected routes.

### Manual acceptance checklist

-   [ ] Passenger can register, log in, and log out.
-   [ ] Passenger can search flights and view accurate results.
-   [ ] Seat inventory reflects database state.
-   [ ] Only available seats can be selected.
-   [ ] Backend rejects stale or duplicate seat requests.
-   [ ] Booking reference and ticket details are returned.
-   [ ] Passenger can view their own bookings only.
-   [ ] Eligible booking can be cancelled.
-   [ ] Cancellation and seat release follow the policy.
-   [ ] Admin can manage permitted flight data.
-   [ ] Passenger cannot access admin endpoints.
-   [ ] Failed workflows leave no partial booking data.

## 10. Security and reliability

-   Hash passwords with Argon2 or bcrypt.
-   Use HTTPS in deployed environments.
-   Store secrets in environment variables or a secrets manager.
-   Validate all input on the backend.
-   Use SQLAlchemy parameterized queries; never concatenate untrusted
    SQL.
-   Enforce role checks and resource ownership in FastAPI.
-   Rate-limit login and registration in production.
-   Use short-lived access tokens and document token storage.
-   Configure CORS for trusted origins only.
-   Do not log passwords, tokens, or payment secrets.
-   Use transactions for multi-step workflows.
-   Configure database connection pooling and timeouts.
-   Back up the database and test restoration.
-   Log errors without exposing internal exception details to clients.

## 11. Deployment

-   **Frontend:** run `npm run build` and serve the generated static
    assets using static hosting or a web server.
-   **Backend:** run FastAPI/Uvicorn behind a production reverse proxy
    or supported application platform. Disable development reload.
-   **Database:** use managed MySQL or a secured MySQL server. Do not
    expose MySQL publicly without strict network and access controls.

Production checklist: - Production secrets and environment variables
configured. - HTTPS enabled. - CORS limited to production frontend
origin. - Alembic migrations applied as a controlled release step. -
Least-privilege MySQL account configured. - Logs, health checks,
backups, and monitoring enabled. - Smoke tests completed after
deployment.

Docker Compose is optional for local development and is not
automatically a production security configuration.

## 12. Implementation milestones

1.  **Requirements and ERD:** finalize entities, attributes, keys,
    cardinalities, roles, and booking/payment/cancellation rules.
    Deliver approved ERD and data dictionary.
2.  **MySQL:** create schema, constraints, indexes, views,
    procedures/triggers required by rubric, and seed data. Deliver
    working database.
3.  **FastAPI foundation:** create project structure, settings,
    SQLAlchemy models, Alembic, repositories, schemas, and health
    endpoint. Deliver API connected to MySQL.
4.  **Authentication and search:** implement registration, login, user
    dependency, roles, airport and flight search, and seat availability.
    Deliver tested APIs.
5.  **Booking workflows:** implement transactional booking,
    ticket/reference creation, payment design, cancellation, and
    concurrency protection. Deliver reservation APIs.
6.  **React:** build routes, auth state, search, results, seat map,
    booking, history, and admin UI. Deliver connected frontend.
7.  **Integration:** run automated and manual tests, fix edge cases, and
    verify docs and ERD consistency. Deliver demonstrable application.

## 13. Coding conventions

**Python** - Type hints; `snake_case` for functions/modules;
`PascalCase` for classes. - Short route handlers; business logic in
services. - Use dependency injection for sessions and current user. -
Handle expected errors explicitly.

**React** - `PascalCase` component names/files; `camelCase`
variables/functions. - Keep components focused and reusable. -
Centralize API calls. - Keep secrets out of frontend code.

**SQL** - Consistent table/column naming. - Explicit constraint/index
names. - Foreign keys for relationships. - `DECIMAL` for money. -
Document status values and constraints.

**Git commit examples**

``` text
feat(auth): add passenger registration and login
feat(flights): implement flight search
feat(bookings): add transactional seat reservation
feat(ui): build flight search and results pages
fix(bookings): prevent duplicate seat reservation
docs: update setup and API documentation
```

## 14. Definition of done

The system is ready for demonstration when: 1. MySQL schema matches the
approved ER diagram. 2. FastAPI is the only application interface to the
database. 3. React communicates with FastAPI through documented APIs. 4.
Passenger/admin permissions are enforced server-side. 5. Booking and
cancellation remain consistent after errors and concurrent requests. 6.
Required DBMS concepts are implemented and demonstrable. 7. A new
developer can run the project using the README. 8. Core workflows pass
automated and manual tests. 9. SQL, ORM models, API contracts, and UI
use consistent names and rules. 10. No real secrets or payment
credentials are committed.

## 15. Decisions to confirm before coding

Confirm these against the final ER diagram and project requirements: -
Does the final ERD contain exactly the 11 baseline entities above, or
are there additional entities? - Can one booking include multiple
passengers/tickets? - Are seats assigned during booking or later? - Are
temporary seat holds required? - Is payment simulated or connected to a
gateway? - What are the cancellation deadline, refund calculation, and
seat-release rules? - Can admins manage airlines, airports, aircraft,
and seat layouts, or only flights? - Which specific views, stored
procedures, triggers, and indexes are required for evaluation?

The final ERD is authoritative. Once confirmed, the MySQL schema,
SQLAlchemy models, Pydantic schemas, services, API contracts, and React
workflows must all implement the same entities and business rules.
