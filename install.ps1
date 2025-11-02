# Finamente Installation Script for Windows (PowerShell)
# This script automates the installation process with proper checks and virtual environments
# Supports both Docker Compose and local installation methods

$ErrorActionPreference = "Stop"

# Colors for output
function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Cyan
}

function Write-Success {
    param([string]$Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

function Write-Header {
    param([string]$Message)
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host $Message -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
}

# Detect OS
function Detect-OS {
    $os = Get-CimInstance Win32_OperatingSystem
    Write-Success "Detected OS: Windows ($($os.Caption))"
    return "windows"
}

# Check if command exists
function Test-CommandExists {
    param([string]$Command)
    $null = Get-Command $Command -ErrorAction SilentlyContinue
    return $?
}

# Check Python installation
function Test-PythonInstallation {
    Write-Info "Checking Python installation..."
    
    if (-not (Test-CommandExists "python")) {
        Write-Error "Python is not installed!"
        Write-Info "Please install Python 3.11 or higher from https://www.python.org/downloads/"
        exit 1
    }
    
    $pythonVersionOutput = python --version 2>&1
    $pythonVersion = $pythonVersionOutput -replace "Python ", ""
    $versionParts = $pythonVersion.Split('.')
    $major = [int]$versionParts[0]
    $minor = [int]$versionParts[1]
    
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 11)) {
        Write-Error "Python 3.11 or higher is required. Found: $pythonVersion"
        exit 1
    }
    
    Write-Success "Python version: $pythonVersion"
    return $pythonVersion
}

# Check Node.js installation
function Test-NodeJSInstallation {
    Write-Info "Checking Node.js installation..."
    
    if (-not (Test-CommandExists "node")) {
        Write-Error "Node.js is not installed!"
        Write-Info "Please install Node.js 18 or higher from https://nodejs.org/"
        exit 1
    }
    
    $nodeVersion = (node --version) -replace "v", ""
    $major = [int]($nodeVersion.Split('.')[0])
    
    if ($major -lt 18) {
        Write-Error "Node.js 18 or higher is required. Found: $nodeVersion"
        exit 1
    }
    
    Write-Success "Node.js version: $nodeVersion"
    return $nodeVersion
}

# Check npm installation
function Test-NpmInstallation {
    Write-Info "Checking npm installation..."
    
    if (-not (Test-CommandExists "npm")) {
        Write-Error "npm is not installed!"
        exit 1
    }
    
    $npmVersion = npm --version
    $major = [int]($npmVersion.Split('.')[0])
    
    if ($major -lt 9) {
        Write-Warning "npm 9 or higher is recommended. Found: $npmVersion"
    } else {
        Write-Success "npm version: $npmVersion"
    }
    
    return $npmVersion
}

# Check PostgreSQL installation
function Test-PostgreSQLInstallation {
    Write-Info "Checking PostgreSQL installation..."
    
    if (-not (Test-CommandExists "psql")) {
        Write-Warning "PostgreSQL client (psql) is not found in PATH."
        Write-Warning "Please ensure PostgreSQL 15+ is installed and psql is in your PATH."
        Write-Info "You can check if PostgreSQL is installed by looking in Program Files"
    } else {
        try {
            $psqlVersion = (psql --version) -replace "psql \(PostgreSQL\) ", ""
            $major = [int]($psqlVersion.Split('.')[0])
            if ($major -lt 15) {
                Write-Warning "PostgreSQL 15 or higher is recommended. Found version: $psqlVersion"
            } else {
                Write-Success "PostgreSQL client found: $psqlVersion"
            }
        } catch {
            Write-Warning "Could not determine PostgreSQL version"
        }
    }
}

# Check Git installation
function Test-GitInstallation {
    Write-Info "Checking Git installation..."
    
    if (-not (Test-CommandExists "git")) {
        Write-Warning "Git is not installed. Some features may not work properly."
    } else {
        $gitVersion = git --version
        Write-Success "Git found: $gitVersion"
    }
}

# Check Docker installation
function Test-DockerInstallation {
    Write-Info "Checking Docker installation..."
    
    if (-not (Test-CommandExists "docker")) {
        Write-Error "Docker is not installed!"
        Write-Info "Please install Docker Desktop from https://www.docker.com/products/docker-desktop"
        exit 1
    }
    
    try {
        $dockerVersion = docker --version
        Write-Success "Docker found: $dockerVersion"
        return $true
    } catch {
        Write-Error "Docker is not running. Please start Docker Desktop."
        exit 1
    }
}

# Check Docker Compose installation
function Test-DockerComposeInstallation {
    Write-Info "Checking Docker Compose installation..."
    
    # Check for docker compose (v2) or docker-compose (v1)
    $composeV2 = $false
    $composeV1 = $false
    
    try {
        $null = docker compose version 2>&1
        $composeV2 = $true
        $composeVersion = docker compose version --short
        Write-Success "Docker Compose found: $composeVersion (v2)"
        return "docker compose"
    } catch {
        if (Test-CommandExists "docker-compose") {
            try {
                $composeVersion = docker-compose --version
                Write-Success "Docker Compose found: $composeVersion (v1)"
                return "docker-compose"
            } catch {
                Write-Error "Docker Compose is not installed!"
                Write-Info "Please install Docker Compose from https://docs.docker.com/compose/install/"
                exit 1
            }
        } else {
            Write-Error "Docker Compose is not installed!"
            Write-Info "Please install Docker Compose from https://docs.docker.com/compose/install/"
            exit 1
        }
    }
}

# Setup Docker environment
function Setup-Docker {
    param([string]$ComposeCmd)
    
    Write-Header "Setting up Docker Environment"
    
    # Create .env file for docker-compose if it doesn't exist
    if (-not (Test-Path ".env")) {
        Write-Info "Creating .env file for Docker Compose..."
        
        # Generate secret key
        $secretKey = ""
        try {
            $secretKey = python -c "import secrets; print(secrets.token_urlsafe(32))" 2>$null
        } catch {
            # Fallback to PowerShell random generation
            $bytes = New-Object byte[] 32
            $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
            $rng.GetBytes($bytes)
            $secretKey = [Convert]::ToBase64String($bytes)
        }
        
        $envContent = @"
# PostgreSQL Configuration
POSTGRES_USER=finamente_user
POSTGRES_PASSWORD=finamente_password
POSTGRES_DB=finamente

# Backend Configuration
SECRET_KEY=$secretKey
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=development
DEBUG=True
CORS_ORIGINS=http://localhost:5173,http://localhost:5174

# Frontend Configuration
VITE_API_BASE_URL=http://localhost:8000
"@
        
        $envContent | Out-File -FilePath ".env" -Encoding utf8
        Write-Success ".env file created!"
        Write-Warning "Please review and update values in .env if needed!"
    } else {
        Write-Info ".env file already exists, skipping creation."
    }
    
    Write-Info "Building Docker images..."
    if ($ComposeCmd -eq "docker compose") {
        docker compose build
    } else {
        docker-compose build
    }
    
    Write-Success "Docker setup complete!"
}

# Setup Docker Compose installation
function Setup-DockerCompose {
    Write-Header "Docker Compose Installation"
    
    # Check Docker and Docker Compose
    Test-DockerInstallation | Out-Null
    $composeCmd = Test-DockerComposeInstallation
    
    # Setup Docker environment
    Setup-Docker -ComposeCmd $composeCmd
    
    Write-Header "Docker Compose Installation Complete!"
    
    Write-Success "Docker Compose installation completed successfully!"
    Write-Host ""
    Write-Info "Next steps:"
    Write-Host "  1. Start all services:"
    Write-Host "     $composeCmd up -d"
    Write-Host ""
    Write-Host "  2. View logs:"
    Write-Host "     $composeCmd logs -f"
    Write-Host ""
    Write-Host "  3. Stop all services:"
    Write-Host "     $composeCmd down"
    Write-Host ""
    Write-Host "  4. Access the application:"
    Write-Host "     Frontend: http://localhost:5173"
    Write-Host "     Backend API: http://localhost:8000"
    Write-Host "     API Docs: http://localhost:8000/docs"
    Write-Host ""
    Write-Warning "Note: Database migrations will run automatically on first start."
}

# Setup backend
function Setup-Backend {
    Write-Header "Setting up Backend"
    
    Set-Location backend
    
    # Create virtual environment
    if (Test-Path "venv") {
        Write-Warning "Virtual environment already exists. Removing old one..."
        Remove-Item -Recurse -Force venv
    }
    
    Write-Info "Creating Python virtual environment..."
    python -m venv venv
    
    Write-Info "Activating virtual environment..."
    & .\venv\Scripts\Activate.ps1
    
    Write-Info "Upgrading pip..."
    python -m pip install --upgrade pip --quiet
    
    Write-Info "Installing Python dependencies..."
    if (-not (Test-Path "requirements.txt")) {
        Write-Error "requirements.txt not found in backend directory!"
        exit 1
    }
    
    pip install -r requirements.txt --quiet
    
    Write-Success "Backend dependencies installed!"
    
    # Create .env file if it doesn't exist
    if (-not (Test-Path ".env")) {
        Write-Info "Creating .env file template..."
        
        # Generate secret key using Python from the activated venv
        $secretKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
        
        $envContent = @"
# Database Configuration
DATABASE_URL=postgresql://finamente_user:your_password@localhost:5432/finamente

# JWT Configuration
SECRET_KEY=$secretKey
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Settings
DEBUG=True
ENVIRONMENT=development
"@
        
        $envContent | Out-File -FilePath ".env" -Encoding utf8
        Write-Success ".env file created!"
        Write-Warning "Please update DATABASE_URL in backend/.env with your PostgreSQL credentials!"
    } else {
        Write-Info ".env file already exists, skipping creation."
    }
    
    deactivate
    Set-Location ..
}

# Setup frontend
function Setup-Frontend {
    Write-Header "Setting up Frontend"
    
    Set-Location frontend
    
    if (-not (Test-Path "package.json")) {
        Write-Error "package.json not found in frontend directory!"
        exit 1
    }
    
    Write-Info "Installing Node.js dependencies..."
    npm install
    
    Write-Success "Frontend dependencies installed!"
    
    # Create .env.local file if it doesn't exist
    if (-not (Test-Path ".env.local")) {
        Write-Info "Creating .env.local file..."
        
        $envLocalContent = @"
# API Configuration
PUBLIC_API_URL=http://localhost:8000
PUBLIC_API_VERSION=v1
"@
        
        $envLocalContent | Out-File -FilePath ".env.local" -Encoding utf8
        Write-Success ".env.local file created!"
    } else {
        Write-Info ".env.local file already exists, skipping creation."
    }
    
    Set-Location ..
}

# Setup local installation
function Setup-Local {
    Write-Header "Local Installation"
    
    # Detect OS
    Detect-OS | Out-Null
    
    # Check prerequisites
    Write-Header "Checking Prerequisites"
    Test-PythonInstallation | Out-Null
    Test-NodeJSInstallation | Out-Null
    Test-NpmInstallation | Out-Null
    Test-PostgreSQLInstallation
    Test-GitInstallation
    
    Write-Header "All Prerequisites Checked"
    Write-Success "All required tools are installed!"
    
    # Setup backend and frontend
    Setup-Backend
    Setup-Frontend
    
    Write-Header "Local Installation Complete!"
    
    Write-Success "Installation completed successfully!"
    Write-Host ""
    Write-Info "Next steps:"
    Write-Host "  1. Update backend/.env with your PostgreSQL database credentials"
    Write-Host "  2. Ensure PostgreSQL is running and create the database:"
    Write-Host "     psql -U postgres -c 'CREATE DATABASE finamente;'"
    Write-Host "  3. Activate the backend virtual environment and run migrations:"
    Write-Host "     cd backend"
    Write-Host "     .\venv\Scripts\Activate.ps1"
    Write-Host "     alembic upgrade head"
    Write-Host "  4. Start the backend server:"
    Write-Host "     uvicorn app.main:app --reload"
    Write-Host "  5. In a new terminal, start the frontend:"
    Write-Host "     cd frontend"
    Write-Host "     npm run dev"
    Write-Host ""
}

# Main installation function
function Main {
    Write-Header "Finamente Installation Script"
    
    Write-Host ""
    Write-Info "Please choose an installation method:"
    Write-Host ""
    Write-Host "  1) Docker Compose (Recommended) - Uses Docker containers"
    Write-Host "  2) Local Installation - Install dependencies locally"
    Write-Host ""
    
    $choice = Read-Host "Enter your choice (1 or 2)"
    
    switch ($choice) {
        "1" {
            Setup-DockerCompose
        }
        "2" {
            Write-Info ""
            Write-Info "This will:"
            Write-Info "1. Check system requirements"
            Write-Info "2. Set up Python virtual environment"
            Write-Info "3. Install backend dependencies"
            Write-Info "4. Install frontend dependencies"
            Write-Info "5. Create configuration files"
            Write-Host ""
            
            $response = Read-Host "Continue with local installation? (y/n)"
            if ($response -ne "y" -and $response -ne "Y") {
                Write-Info "Installation cancelled."
                exit 0
            }
            
            Setup-Local
        }
        default {
            Write-Error "Invalid choice. Please select 1 or 2."
            exit 1
        }
    }
}

# Run main function
Main

