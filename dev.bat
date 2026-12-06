@echo off
setlocal EnableDelayedExpansion

echo ============================================
echo   Airline Reservation System - Dev Launcher
echo ============================================
echo.

if not exist "backend\.venv\Scripts\python.exe" (
    echo [ERROR] Backend virtual environment not found at backend\.venv
    echo Run: python -m venv backend\.venv ^&^& backend\.venv\Scripts\pip install -r backend\requirements.txt
    pause
    exit /b 1
)

if not exist "frontend\node_modules" (
    echo [ERROR] Frontend dependencies not found at frontend\node_modules
    echo Run: cd frontend ^&^& npm install
    pause
    exit /b 1
)

set "MYSQL_USER=root"
set /p "MYSQL_USER=Enter MySQL Workbench username [root]: "
if "!MYSQL_USER!"=="" set "MYSQL_USER=root"

set "MYSQL_PASS="
set /p "MYSQL_PASS=Enter MySQL Workbench password: "

set "MYSQL_HOST=localhost"
set "MYSQL_PORT=3306"
set "MYSQL_DB=airline_reservation"

if not exist "backend\.env" (
    echo [INFO] Creating backend\.env from backend\.env.example
    copy "backend\.env.example" "backend\.env" >nul
)

if not exist "frontend\.env" (
    echo [INFO] Creating frontend\.env from frontend\.env.example
    copy "frontend\.env.example" "frontend\.env" >nul
)

echo [INFO] Updating backend\.env with MySQL credentials...
backend\.venv\Scripts\python.exe -c "import os, urllib.parse; from pathlib import Path; env_path = Path('backend/.env'); u = urllib.parse.quote_plus(os.environ['MYSQL_USER']); p = urllib.parse.quote_plus(os.environ['MYSQL_PASS']); url = f'mysql+pymysql://{u}:{p}@localhost:3306/airline_reservation'; lines = env_path.read_text(encoding='utf-8').splitlines(); out = [f'DATABASE_URL={url}' if l.startswith('DATABASE_URL=') else l for l in lines]; env_path.write_text('\n'.join(out) + '\n', encoding='utf-8')"
if errorlevel 1 (
    echo [ERROR] Failed to update backend\.env
    pause
    exit /b 1
)

set "MYSQL_EXE=C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"
if exist "%MYSQL_EXE%" (
    echo [INFO] Verifying MySQL connection and initializing schema...
    "%MYSQL_EXE%" -u "!MYSQL_USER!" -p"!MYSQL_PASS!" -e "CREATE DATABASE IF NOT EXISTS airline_reservation CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    if errorlevel 1 (
        echo [ERROR] MySQL login failed. Please check your MySQL Workbench username and password.
        pause
        exit /b 1
    )
    "%MYSQL_EXE%" -u "!MYSQL_USER!" -p"!MYSQL_PASS!" airline_reservation < "database\schema.sql"
    "%MYSQL_EXE%" -u "!MYSQL_USER!" -p"!MYSQL_PASS!" airline_reservation < "database\views.sql"
    "%MYSQL_EXE%" -u "!MYSQL_USER!" -p"!MYSQL_PASS!" airline_reservation < "database\procedures.sql"
    "%MYSQL_EXE%" -u "!MYSQL_USER!" -p"!MYSQL_PASS!" airline_reservation < "database\triggers.sql"
    echo [INFO] Seeding development data...
    cd /d "%~dp0backend"
    .venv\Scripts\python.exe -m app.db.seed
    cd /d "%~dp0"
) else (
    echo [WARN] mysql.exe not found at "%MYSQL_EXE%". Skipping SQL script initialization.
)

echo.
echo [INFO] Starting FastAPI Backend on http://localhost:8000 ...
start "Airline Backend (FastAPI)" cmd /k "cd /d "%~dp0backend" && .venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"

echo [INFO] Starting React Frontend on http://localhost:5173 ...
start "Airline Frontend (Vite)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo Both servers launched!
echo   - Frontend:    http://localhost:5173
echo   - Backend API: http://localhost:8000
echo   - Swagger UI:  http://localhost:8000/docs
echo.
endlocal
