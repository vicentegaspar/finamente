@echo off
REM Finamente Installation Script for Windows (Batch)
REM This script automates the installation process with proper checks and virtual environments
REM Supports local installation only (for Docker Compose, use install.ps1 or manual setup)

setlocal enabledelayedexpansion

echo.
echo ========================================
echo Finamente Installation Script
echo ========================================
echo.
echo NOTE: This script performs LOCAL installation only.
echo For Docker Compose installation, please use install.ps1 or
echo follow the Docker Compose Quick Start guide in README.md
echo.
echo This script will:
echo 1. Check system requirements
echo 2. Set up Python virtual environment
echo 3. Install backend dependencies
echo 4. Install frontend dependencies
echo 5. Create configuration files
echo.

set /p continue="Continue with local installation? (y/n): "
if /i not "%continue%"=="y" (
    echo Installation cancelled.
    echo.
    echo For Docker Compose installation, please:
    echo 1. Use install.ps1 (PowerShell), or
    echo 2. Follow the Docker Compose Quick Start guide in README.md
    exit /b 0
)

echo.
echo ========================================
echo Checking Prerequisites
echo ========================================
echo.

REM Check Python
echo [INFO] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed!
    echo [INFO] Please install Python 3.11 or higher from https://www.python.org/downloads/
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [SUCCESS] Python version: %PYTHON_VERSION%

REM Check Node.js
echo [INFO] Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed!
    echo [INFO] Please install Node.js 18 or higher from https://nodejs.org/
    exit /b 1
)
for /f "tokens=1 delims=v" %%i in ('node --version') do set NODE_VERSION=%%i
echo [SUCCESS] Node.js version: v%NODE_VERSION%

REM Check npm
echo [INFO] Checking npm installation...
npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] npm is not installed!
    exit /b 1
)
for /f "tokens=1" %%i in ('npm --version') do set NPM_VERSION=%%i
echo [SUCCESS] npm version: %NPM_VERSION%

REM Check PostgreSQL
echo [INFO] Checking PostgreSQL installation...
psql --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] PostgreSQL client (psql) is not found in PATH.
    echo [WARNING] Please ensure PostgreSQL 15+ is installed and psql is in your PATH.
) else (
    echo [SUCCESS] PostgreSQL client found
)

REM Check Git
echo [INFO] Checking Git installation...
git --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Git is not installed. Some features may not work properly.
) else (
    for /f "tokens=*" %%i in ('git --version') do echo [SUCCESS] Git found: %%i
)

echo.
echo ========================================
echo Setting up Backend
echo ========================================
echo.

cd backend
if not exist "requirements.txt" (
    echo [ERROR] requirements.txt not found in backend directory!
    exit /b 1
)

REM Create virtual environment
if exist "venv" (
    echo [WARNING] Virtual environment already exists. Removing old one...
    rmdir /s /q venv
)

echo [INFO] Creating Python virtual environment...
python -m venv venv

echo [INFO] Activating virtual environment and upgrading pip...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet

echo [INFO] Installing Python dependencies...
pip install -r requirements.txt --quiet

echo [SUCCESS] Backend dependencies installed!

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo [INFO] Creating .env file template...
    
    REM Generate secret key using Python from the activated venv
    for /f "delims=" %%i in ('python -c "import secrets; print(secrets.token_urlsafe(32))"') do set SECRET_KEY=%%i
    
    (
        echo # Database Configuration
        echo DATABASE_URL=postgresql://finamente_user:your_password@localhost:5432/finamente
        echo.
        echo # JWT Configuration
        echo SECRET_KEY=!SECRET_KEY!
        echo ALGORITHM=HS256
        echo ACCESS_TOKEN_EXPIRE_MINUTES=30
        echo.
        echo # Application Settings
        echo DEBUG=True
        echo ENVIRONMENT=development
    ) > .env
    echo [SUCCESS] .env file created!
    echo [WARNING] Please update DATABASE_URL in backend/.env with your PostgreSQL credentials!
) else (
    echo [INFO] .env file already exists, skipping creation.
)

deactivate
cd ..

echo.
echo ========================================
echo Setting up Frontend
echo ========================================
echo.

cd frontend
if not exist "package.json" (
    echo [ERROR] package.json not found in frontend directory!
    exit /b 1
)

echo [INFO] Installing Node.js dependencies...
call npm install

echo [SUCCESS] Frontend dependencies installed!

REM Create .env.local file if it doesn't exist
if not exist ".env.local" (
    echo [INFO] Creating .env.local file...
    (
        echo # API Configuration
        echo PUBLIC_API_URL=http://localhost:8000
        echo PUBLIC_API_VERSION=v1
    ) > .env.local
    echo [SUCCESS] .env.local file created!
) else (
    echo [INFO] .env.local file already exists, skipping creation.
)

cd ..

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.

echo [SUCCESS] Installation completed successfully!
echo.
echo Next steps:
echo   1. Update backend/.env with your PostgreSQL database credentials
echo   2. Ensure PostgreSQL is running and create the database:
echo      psql -U postgres -c "CREATE DATABASE finamente;"
echo   3. Activate the backend virtual environment and run migrations:
echo      cd backend
echo      venv\Scripts\activate.bat
echo      alembic upgrade head
echo   4. Start the backend server:
echo      uvicorn app.main:app --reload
echo   5. In a new terminal, start the frontend:
echo      cd frontend
echo      npm run dev
echo.

pause

