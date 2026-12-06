# Airline Reservation System

Full-stack Airline Reservation System built with **MySQL 8.x**, **Python 3.11+ / FastAPI / SQLAlchemy 2.x / Alembic**, and **React / Vite**.

## Architecture

- **Database (`database/`)**: MySQL 8.x InnoDB schema (11 entities), views, stored procedures, triggers, and seed data.
- **Backend (`backend/`)**: FastAPI REST API (`/api/v1`) with layered Routers -> Schemas -> Services -> Repositories -> SQLAlchemy Models. Enforces JWT authentication, role/ownership checks, server-side fare calculation, and transactional `SELECT ... FOR UPDATE` seat locking.
- **Frontend (`frontend/`)**: React + Vite SPA with React Router, `AuthContext`, centralized Axios API client, flight search, interactive seat map, simulated payment, booking history/cancellation, and admin dashboard.

## Local Setup

### 1. Database (MySQL 8.x)
```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/views.sql
mysql -u root -p < database/procedures.sql
mysql -u root -p < database/triggers.sql
mysql -u root -p < database/seed.sql
```

### 2. Backend (FastAPI)
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your MySQL credentials & JWT secret
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```
- API Docs (Swagger): `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### 3. Frontend (React + Vite)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
- App URL: `http://localhost:5173`

## Testing
- Backend: `cd backend && pytest`
- Frontend: `cd frontend && npm test`
