#!/bin/bash
#
# Finamente Installation Script for macOS and Linux
# This script automates the installation process with proper checks and virtual environments
# Supports both Docker Compose and local installation methods
#

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Print functions
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo ""
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
}

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        print_success "Detected OS: Linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
        print_success "Detected OS: macOS"
    else
        print_error "Unsupported operating system: $OSTYPE"
        exit 1
    fi
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python installation
check_python() {
    print_info "Checking Python installation..."
    
    if ! command_exists python3; then
        print_error "Python 3 is not installed!"
        print_info "Please install Python 3.11 or higher from https://www.python.org/downloads/"
        exit 1
    fi
    
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 11 ]); then
        print_error "Python 3.11 or higher is required. Found: $PYTHON_VERSION"
        exit 1
    fi
    
    print_success "Python version: $PYTHON_VERSION"
}

# Check Node.js installation
check_nodejs() {
    print_info "Checking Node.js installation..."
    
    if ! command_exists node; then
        print_error "Node.js is not installed!"
        print_info "Please install Node.js 18 or higher from https://nodejs.org/"
        exit 1
    fi
    
    NODE_VERSION=$(node --version | sed 's/v//')
    NODE_MAJOR=$(echo $NODE_VERSION | cut -d. -f1)
    
    if [ "$NODE_MAJOR" -lt 18 ]; then
        print_error "Node.js 18 or higher is required. Found: $NODE_VERSION"
        exit 1
    fi
    
    print_success "Node.js version: $NODE_VERSION"
}

# Check npm installation
check_npm() {
    print_info "Checking npm installation..."
    
    if ! command_exists npm; then
        print_error "npm is not installed!"
        exit 1
    fi
    
    NPM_VERSION=$(npm --version)
    NPM_MAJOR=$(echo $NPM_VERSION | cut -d. -f1)
    
    if [ "$NPM_MAJOR" -lt 9 ]; then
        print_warning "npm 9 or higher is recommended. Found: $NPM_VERSION"
    else
        print_success "npm version: $NPM_VERSION"
    fi
}

# Check PostgreSQL installation
check_postgresql() {
    print_info "Checking PostgreSQL installation..."
    
    if ! command_exists psql; then
        print_warning "PostgreSQL client (psql) is not found in PATH."
        print_warning "Please ensure PostgreSQL 15+ is installed and psql is in your PATH."
        print_info "You can check if PostgreSQL is running with: pg_isready"
    else
        PSQL_VERSION=$(psql --version 2>&1 | awk '{print $3}' | cut -d. -f1)
        if [ "$PSQL_VERSION" -lt 15 ]; then
            print_warning "PostgreSQL 15 or higher is recommended. Found version: $(psql --version)"
        else
            print_success "PostgreSQL client found: $(psql --version)"
        fi
    fi
}

# Check Git installation
check_git() {
    print_info "Checking Git installation..."
    
    if ! command_exists git; then
        print_warning "Git is not installed. Some features may not work properly."
    else
        print_success "Git found: $(git --version)"
    fi
}

# Check Docker installation
check_docker() {
    print_info "Checking Docker installation..."
    
    if ! command_exists docker; then
        print_error "Docker is not installed!"
        print_info "Please install Docker from https://www.docker.com/get-started"
        exit 1
    fi
    
    print_success "Docker found: $(docker --version)"
}

# Check Docker Compose installation
check_docker_compose() {
    print_info "Checking Docker Compose installation..."
    
    # Check for docker compose (v2) or docker-compose (v1)
    if docker compose version > /dev/null 2>&1; then
        COMPOSE_VERSION=$(docker compose version --short)
        print_success "Docker Compose found: $COMPOSE_VERSION"
        DOCKER_COMPOSE_CMD="docker compose"
    elif command_exists docker-compose; then
        COMPOSE_VERSION=$(docker-compose --version | awk '{print $3}' | sed 's/,//')
        print_success "Docker Compose found: $COMPOSE_VERSION"
        DOCKER_COMPOSE_CMD="docker-compose"
    else
        print_error "Docker Compose is not installed!"
        print_info "Please install Docker Compose from https://docs.docker.com/compose/install/"
        exit 1
    fi
}

# Setup Docker environment
setup_docker() {
    print_header "Setting up Docker Environment"
    
    # Create .env file for docker-compose if it doesn't exist
    if [ ! -f ".env" ]; then
        print_info "Creating .env file for Docker Compose..."
        SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))' 2>/dev/null || openssl rand -hex 32)
        cat > .env << EOF
# PostgreSQL Configuration
POSTGRES_USER=finamente_user
POSTGRES_PASSWORD=finamente_password
POSTGRES_DB=finamente

# Backend Configuration
SECRET_KEY=$SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=development
DEBUG=True
CORS_ORIGINS=http://localhost:5173,http://localhost:5174

# Frontend Configuration
VITE_API_BASE_URL=http://localhost:8000
EOF
        print_success ".env file created!"
        print_warning "Please review and update values in .env if needed!"
    else
        print_info ".env file already exists, skipping creation."
    fi
    
    print_info "Building Docker images..."
    $DOCKER_COMPOSE_CMD build
    
    print_success "Docker setup complete!"
}

# Setup Docker Compose installation
setup_docker_compose() {
    print_header "Docker Compose Installation"
    
    # Check Docker and Docker Compose
    check_docker
    check_docker_compose
    
    # Setup Docker environment
    setup_docker
    
    print_header "Docker Compose Installation Complete!"
    
    print_success "Docker Compose installation completed successfully!"
    echo ""
    print_info "Next steps:"
    echo "  1. Start all services:"
    echo "     $DOCKER_COMPOSE_CMD up -d"
    echo ""
    echo "  2. View logs:"
    echo "     $DOCKER_COMPOSE_CMD logs -f"
    echo ""
    echo "  3. Stop all services:"
    echo "     $DOCKER_COMPOSE_CMD down"
    echo ""
    echo "  4. Access the application:"
    echo "     Frontend: http://localhost:5173"
    echo "     Backend API: http://localhost:8000"
    echo "     API Docs: http://localhost:8000/docs"
    echo ""
    print_warning "Note: Database migrations will run automatically on first start."
}

# Setup backend
setup_backend() {
    print_header "Setting up Backend"
    
    cd backend
    
    # Create virtual environment
    if [ -d "venv" ]; then
        print_warning "Virtual environment already exists. Removing old one..."
        rm -rf venv
    fi
    
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    
    print_info "Activating virtual environment..."
    source venv/bin/activate
    
    print_info "Upgrading pip..."
    pip install --upgrade pip --quiet
    
    print_info "Installing Python dependencies..."
    if [ ! -f "requirements.txt" ]; then
        print_error "requirements.txt not found in backend directory!"
        exit 1
    fi
    
    pip install -r requirements.txt --quiet
    
    print_success "Backend dependencies installed!"
    
    # Create .env file if it doesn't exist
    if [ ! -f ".env" ]; then
        print_info "Creating .env file template..."
        # Generate secret key using the activated venv python
        SECRET_KEY=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')
        cat > .env << EOF
# Database Configuration
DATABASE_URL=postgresql://finamente_user:your_password@localhost:5432/finamente

# JWT Configuration
SECRET_KEY=$SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application Settings
DEBUG=True
ENVIRONMENT=development
EOF
        print_success ".env file created!"
        print_warning "Please update DATABASE_URL in backend/.env with your PostgreSQL credentials!"
    else
        print_info ".env file already exists, skipping creation."
    fi
    
    deactivate
    cd ..
}

# Setup frontend
setup_frontend() {
    print_header "Setting up Frontend"
    
    cd frontend
    
    if [ ! -f "package.json" ]; then
        print_error "package.json not found in frontend directory!"
        exit 1
    fi
    
    print_info "Installing Node.js dependencies..."
    npm install
    
    print_success "Frontend dependencies installed!"
    
    # Create .env.local file if it doesn't exist
    if [ ! -f ".env.local" ]; then
        print_info "Creating .env.local file..."
        cat > .env.local << EOF
# API Configuration
PUBLIC_API_URL=http://localhost:8000
PUBLIC_API_VERSION=v1
EOF
        print_success ".env.local file created!"
    else
        print_info ".env.local file already exists, skipping creation."
    fi
    
    cd ..
}

# Setup local installation
setup_local() {
    print_header "Local Installation"
    
    # Detect OS
    detect_os
    
    # Check prerequisites
    print_header "Checking Prerequisites"
    check_python
    check_nodejs
    check_npm
    check_postgresql
    check_git
    
    print_header "All Prerequisites Checked"
    print_success "All required tools are installed!"
    
    # Setup backend and frontend
    setup_backend
    setup_frontend
    
    print_header "Local Installation Complete!"
    
    print_success "Installation completed successfully!"
    echo ""
    print_info "Next steps:"
    echo "  1. Update backend/.env with your PostgreSQL database credentials"
    echo "  2. Ensure PostgreSQL is running and create the database:"
    echo "     psql -U postgres -c 'CREATE DATABASE finamente;'"
    echo "  3. Activate the backend virtual environment and run migrations:"
    echo "     cd backend"
    echo "     source venv/bin/activate"
    echo "     alembic upgrade head"
    echo "  4. Start the backend server:"
    echo "     uvicorn app.main:app --reload"
    echo "  5. In a new terminal, start the frontend:"
    echo "     cd frontend"
    echo "     npm run dev"
    echo ""
}

# Main installation function
main() {
    print_header "Finamente Installation Script"
    
    echo ""
    print_info "Please choose an installation method:"
    echo ""
    echo "  1) Docker Compose (Recommended) - Uses Docker containers"
    echo "  2) Local Installation - Install dependencies locally"
    echo ""
    
    read -p "Enter your choice (1 or 2): " -n 1 -r
    echo ""
    
    case $REPLY in
        1)
            setup_docker_compose
            ;;
        2)
            print_info ""
            print_info "This will:"
            print_info "1. Check system requirements"
            print_info "2. Set up Python virtual environment"
            print_info "3. Install backend dependencies"
            print_info "4. Install frontend dependencies"
            print_info "5. Create configuration files"
            echo ""
            
            read -p "Continue with local installation? (y/n) " -n 1 -r
            echo ""
            if [[ ! $REPLY =~ ^[Yy]$ ]]; then
                print_info "Installation cancelled."
                exit 0
            fi
            
            setup_local
            ;;
        *)
            print_error "Invalid choice. Please select 1 or 2."
            exit 1
            ;;
    esac
}

# Run main function
main

