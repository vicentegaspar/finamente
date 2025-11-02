# Finamente - Personal Finance Management System

## 📖 About the Application

**Finamente** is a comprehensive personal finance management application designed to help individuals and families take complete control of their financial lives. In an era where financial planning is increasingly complex, Finamente provides a centralized platform to manage, track, and analyze all aspects of personal finance.

### Purpose

The primary purpose of Finamente is to empower users with the tools and insights needed to make informed financial decisions. By consolidating all financial information into one intuitive platform, users can:

- **Gain Financial Clarity**: Get a complete picture of income, expenses, assets, and liabilities in real-time
- **Plan for the Future**: Set and track financial goals, create budgets, and plan for major purchases
- **Avoid Financial Pitfalls**: Get alerts on bills, budgets, and important financial deadlines
- **Build Wealth**: Track investments, manage debts, and optimize savings strategies
- **Make Data-Driven Decisions**: Access comprehensive reports and analytics to understand spending patterns

### Problem It Solves in Society

In today's fast-paced world, managing personal finances has become increasingly challenging:

1. **Financial Fragmentation**: Many people use multiple tools (spreadsheets, bank apps, payment apps) to track finances, leading to incomplete financial visibility

2. **Lack of Financial Planning**: Without proper tools, individuals struggle to plan for emergencies, retirement, or major life events, leading to financial stress

3. **Debt Management Challenges**: Rising debt levels require better tracking and management tools to help people stay on top of payments and reduce debt effectively

4. **Investment Tracking Complexity**: As people diversify their investments across different platforms, tracking performance becomes difficult

5. **Bill and Subscription Overload**: The proliferation of subscriptions and recurring bills makes it easy to lose track of expenses and deadlines

6. **Budget Adherence**: Creating a budget is easy, but sticking to it requires constant monitoring and alerts

7. **Financial Goal Achievement**: Setting savings goals without tracking mechanisms makes it difficult to stay motivated and measure progress

Finamente addresses these challenges by providing a unified, user-friendly platform that integrates all aspects of personal finance management, making financial wellness accessible to everyone.

---

## ✨ Current Features

Finamente offers a wide range of features organized into core modules:

### Core Features

- **🔐 Authentication & Security**
  - Secure user authentication with JWT tokens
  - Password encryption using bcrypt
  - User settings and preferences management

- **💰 Transaction Management**
  - Income and expense tracking
  - Transaction categorization
  - Transaction status management (pending, completed, cancelled)
  - Recurring transaction support
  - Transaction classification and tagging

- **💳 Wallet Management**
  - Multiple wallet support
  - Wallet balance tracking
  - Wallet categorization

- **📊 Dashboard & Analytics**
  - Real-time financial overview
  - Spending and income visualizations
  - Financial reports and insights
  - Chart-based data visualization

- **📁 Category Management**
  - Custom income and expense categories
  - Category-based spending analysis

### Financial Planning Features

- **💵 Budget Management**
  - Create budgets for categories
  - Budget period management (monthly, weekly, yearly)
  - Budget status tracking and alerts
  - Budget vs. actual spending comparison

- **🎯 Savings Goals**
  - Create multiple savings goals
  - Track progress toward goals
  - Priority-based goal management
  - Savings status tracking

- **💳 Credit Card Management**
  - Track multiple credit cards
  - Credit limit monitoring
  - Card brand tracking
  - Spending analysis per card

### Debt & Loan Management

- **💸 Debt Tracking**
  - Track various types of debts
  - Payment frequency management
  - Debt status monitoring
  - Payment history tracking

- **🏦 Loan Management**
  - Personal and business loan tracking
  - Loan direction (borrowed/lent) management
  - Loan status tracking
  - Payment schedule management

### Investment & Wealth Building

- **📈 Investment Tracking**
  - Multiple investment types support
  - Investment status tracking
  - Portfolio performance monitoring
  - Multi-currency support for investments

### Bill & Subscription Management

- **📄 Bill Management**
  - Track recurring and one-time bills
  - Bill type categorization
  - Bill status tracking
  - Due date monitoring

- **🔄 Subscription Management**
  - Track active subscriptions
  - Subscription type categorization
  - Billing frequency management
  - Subscription status tracking

### Income Management

- **💼 Income Source Tracking**
  - Multiple income sources support
  - Income type categorization
  - Payment frequency tracking
  - Income status management

### Organization & Planning

- **📅 Calendar Events**
  - Financial event scheduling
  - Event type categorization
  - Event status tracking
  - Important date reminders

- **🔔 Reminders**
  - Financial reminder system
  - Reminder types and priorities
  - Recurring reminder support
  - Reminder status tracking

- **🎁 Wishlist Management**
  - Track desired purchases
  - Priority-based wishlist items
  - Wishlist status tracking
  - Category-based organization

### Reporting & Export

- **📊 Reports**
  - Comprehensive financial reports
  - Customizable report generation
  - Date range filtering
  - Multiple export formats

- **📤 Export Functionality**
  - PDF export for reports and statements
  - CSV export for data analysis
  - XLSX export for Excel compatibility
  - Transaction-based filtering and export

---

## 🚀 Planned Features

Based on our development roadmap, the following features are planned for future releases:

### High Priority

- **🔍 Global Search**
  - Unified search across all financial data
  - Advanced filtering capabilities
  - Search history

- **⚙️ User Settings & Preferences**
  - Comprehensive settings page
  - Currency preferences
  - Notification preferences
  - Privacy settings
  - Password change functionality

- **📧 Notification System**
  - Email notifications
  - Budget alerts
  - Bill due date reminders
  - Payment reminders

- **📥 Bank Statement Import**
  - CSV/OFX/QIF file import
  - Automatic transaction recognition
  - Duplicate transaction detection
  - Bank reconciliation

### Medium Priority

- **📎 File Attachments**
  - Upload receipts and invoices
  - Document storage for transactions
  - OCR for receipt data extraction
  - PDF and image support

- **🔄 Backup & Restore**
  - Complete data export
  - Backup import functionality
  - Cloud synchronization
  - Data portability

- **🤖 Automated Reminders**
  - Background job processing
  - Automatic reminder delivery
  - Smart reminder scheduling

- **📊 Advanced Analytics**
  - Financial forecasting
  - Trend analysis
  - Spending predictions
  - Category time-series analysis

- **🏆 Goals Dashboard**
  - Visual goals dashboard
  - Aggregated progress tracking
  - Goal achievement suggestions

### Future Enhancements

- **🌍 Multi-Currency Support**
  - Full multi-currency support across all modules
  - Automatic currency conversion
  - Real-time exchange rates
  - Multi-currency reports

- **🏦 Open Banking Integration**
  - Bank API connectivity
  - Automatic transaction sync
  - Multi-account aggregation
  - Real-time balance updates

- **📱 Mobile Application**
  - Native iOS and Android apps
  - Progressive Web App (PWA)
  - Mobile push notifications
  - Offline functionality

- **👥 Collaboration Features**
  - Share wallets with family members
  - Granular permissions
  - Transaction comments
  - Expense approvals

- **🤝 Reconciliation System**
  - Automatic transaction matching
  - Reconciliation status tracking
  - Reconciliation reports

- **🏷️ Advanced Tagging**
  - Global tagging system
  - Multi-tag filtering
  - Intelligent auto-tagging

---

## 📋 Installation Tutorial

### Minimum Requirements

Before installing Finamente, ensure your system meets the following minimum requirements:

#### Docker Compose Installation (Recommended)

- **Docker**: 20.10 or higher
- **Docker Compose**: 2.0 or higher (or docker-compose 1.29+)
- **Operating System**: 
  - macOS 10.15 or higher
  - Linux (Ubuntu 20.04+, Debian 10+, or similar)
  - Windows 10 or higher (with WSL2 for best experience)

**Note**: With Docker Compose, all dependencies (PostgreSQL, Python, Node.js) are included in containers, so you don't need to install them separately.

#### Local Installation Requirements

##### Backend Requirements

- **Python**: 3.11 or higher
- **PostgreSQL**: 15.0 or higher
- **pip**: Latest version
- **Operating System**: 
  - macOS 10.15 or higher
  - Linux (Ubuntu 20.04+, Debian 10+, or similar)
  - Windows 10 or higher

##### Frontend Requirements

- **Node.js**: 18.0 or higher
- **npm**: 9.0 or higher (or yarn 1.22+)
- **Operating System**: Same as backend

##### Additional Requirements

- **Git**: For cloning the repository
- **Text Editor**: VS Code, Sublime Text, or any preferred editor
- **Database Client** (Optional): pgAdmin, DBeaver, or any PostgreSQL client for database management

### 🤖 Automated Installation (Recommended)

We provide automated installation scripts that support both Docker Compose and local installation methods. The scripts handle all the setup steps, including:
- ✅ Installation method selection (Docker Compose or Local)
- ✅ OS detection and compatibility checks
- ✅ Version verification for required tools
- ✅ Automatic virtual environment creation (for local installation)
- ✅ Docker image building and setup (for Docker Compose)
- ✅ Dependency installation
- ✅ Configuration file generation

#### Installation Methods

**Docker Compose (Recommended)**
- All services run in containers
- No need to install Python, Node.js, or PostgreSQL locally
- Automatic database setup and migrations
- Easy to start, stop, and manage services

**Local Installation**
- Install dependencies directly on your system
- More control over the environment
- Useful for development and debugging

#### Quick Start with Automated Scripts

**For macOS and Linux:**
```bash
# Make the script executable (if needed)
chmod +x install.sh

# Run the installation script
./install.sh
```

**For Windows (PowerShell - Recommended):**
```powershell
# Open PowerShell as Administrator (if required)
# Set execution policy (if needed, run once)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run the installation script
.\install.ps1
```

**For Windows (Command Prompt - Alternative):**
```cmd
# Run the batch script
install.bat
```

#### What the Scripts Do

The installation scripts automatically:

**For Docker Compose Installation:**

1. **System Checks**:
   - Detect your operating system
   - Verify Docker installation and version
   - Verify Docker Compose installation (v2 or v1)

2. **Docker Setup**:
   - Create `.env` file in project root with default configuration
   - Generate a secure `SECRET_KEY` for JWT authentication
   - Build Docker images for backend, frontend, and PostgreSQL
   - Configure Docker network and volumes

**For Local Installation:**

1. **System Checks**:
   - Detect your operating system
   - Verify Python 3.11+ installation and version
   - Verify Node.js 18+ installation and version
   - Check npm 9+ availability
   - Verify PostgreSQL client (psql) availability
   - Check Git installation (optional)

2. **Backend Setup**:
   - Create a Python virtual environment (`backend/venv`)
   - Upgrade pip to the latest version
   - Install all Python dependencies from `requirements.txt`
   - Generate a `backend/.env` file with default configuration (if it doesn't exist)
   - Generate a secure `SECRET_KEY` for JWT authentication

3. **Frontend Setup**:
   - Install all Node.js dependencies via npm
   - Generate a `frontend/.env.local` file with API configuration (if it doesn't exist)

4. **Configuration**:
   - Create backend `.env` template with database and JWT settings
   - Create frontend `.env.local` template with API endpoint settings

#### After Automated Installation

**For Docker Compose Installation:**

Once the script completes successfully:

1. **Start All Services**:
   ```bash
   docker compose up -d
   ```
   Or if using Docker Compose v1:
   ```bash
   docker-compose up -d
   ```

2. **View Logs** (optional):
   ```bash
   docker compose logs -f
   ```

3. **Access the Application**:
   - Frontend: `http://localhost:5173`
   - Backend API: `http://localhost:8000`
   - API Documentation: `http://localhost:8000/docs`

**Note**: Database migrations run automatically when the backend container starts.

**For Local Installation:**

Once the script completes successfully, you need to:

1. **Update Database Configuration**:
   - Edit `backend/.env` and update the `DATABASE_URL` with your PostgreSQL credentials
   - Example: `DATABASE_URL=postgresql://username:password@localhost:5432/finamente`

2. **Create PostgreSQL Database**:
   ```bash
   # Connect to PostgreSQL
   psql -U postgres
   
   # Create database
   CREATE DATABASE finamente;
   
   # Optionally create a user
   CREATE USER finamente_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE finamente TO finamente_user;
   \q
   ```

3. **Run Database Migrations**:
   
   **macOS/Linux:**
   ```bash
   cd backend
   source venv/bin/activate
   alembic upgrade head
   ```
   
   **Windows (PowerShell):**
   ```powershell
   cd backend
   .\venv\Scripts\Activate.ps1
   alembic upgrade head
   ```
   
   **Windows (Command Prompt):**
   ```cmd
   cd backend
   venv\Scripts\activate.bat
   alembic upgrade head
   ```

4. **Start the Application**:
   
   **Backend (Terminal 1):**
   ```bash
   cd backend
   source venv/bin/activate  # On Windows: .\venv\Scripts\Activate.ps1 or venv\Scripts\activate.bat
   uvicorn app.main:app --reload
   ```
   
   **Frontend (Terminal 2):**
   ```bash
   cd frontend
   npm run dev
   ```

#### Troubleshooting Automated Installation

**Docker Compose Issues:**

**Docker Not Running:**
- Ensure Docker Desktop is running (macOS/Windows) or Docker daemon is running (Linux)
- Check with: `docker ps`

**Port Already in Use:**
- If port 5432 (PostgreSQL), 8000 (Backend), or 5173 (Frontend) are in use, you can:
  - Stop the conflicting service
  - Or modify ports in `docker-compose.yml`

**Docker Build Fails:**
- Ensure you have sufficient disk space
- Try cleaning Docker: `docker system prune -a`
- Rebuild: `docker compose build --no-cache`

**Database Not Ready:**
- The backend automatically waits for PostgreSQL to be ready
- Check logs: `docker compose logs backend`

**Local Installation Issues:**

**Script Permissions (macOS/Linux):**
- If you get a "permission denied" error, run: `chmod +x install.sh`

**PowerShell Execution Policy (Windows):**
- If you get an execution policy error, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

**Virtual Environment Already Exists:**
- The script will automatically remove and recreate the virtual environment if it already exists

**Missing Dependencies:**
- The script will check for all required tools and provide clear error messages with installation links if something is missing

**Database Connection Issues:**
- Ensure PostgreSQL is running before creating the database
- Verify your PostgreSQL credentials in the `backend/.env` file
- Check that the database name matches in both the `.env` file and the `CREATE DATABASE` command

---

### 🐳 Docker Compose Quick Start (Manual)

If you prefer to set up Docker Compose manually, follow these steps:

#### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/finamente.git
cd finamente
```

#### Step 2: Create Environment File

Create a `.env` file in the project root:

```bash
touch .env
```

Add the following content (or use the generated one from the install script):

```env
# PostgreSQL Configuration
POSTGRES_USER=finamente_user
POSTGRES_PASSWORD=finamente_password
POSTGRES_DB=finamente

# Backend Configuration
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=development
DEBUG=True
CORS_ORIGINS=http://localhost:5173,http://localhost:5174

# Frontend Configuration
VITE_API_BASE_URL=http://localhost:8000
```

**Important**: Generate a secure `SECRET_KEY` for production use. You can generate one using:
```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
# or
openssl rand -hex 32
```

#### Step 3: Build and Start Services

```bash
# Build Docker images
docker compose build

# Start all services in detached mode
docker compose up -d
```

#### Step 4: Verify Installation

1. **Check Service Status**:
   ```bash
   docker compose ps
   ```

2. **View Logs**:
   ```bash
   docker compose logs -f
   ```

3. **Access the Application**:
   - Frontend: `http://localhost:5173`
   - Backend API: `http://localhost:8000`
   - API Documentation: `http://localhost:8000/docs`

#### Step 5: Stop Services

When you're done, stop all services:

```bash
# Stop services (keeps containers)
docker compose stop

# Stop and remove containers (keeps volumes)
docker compose down

# Stop and remove everything including volumes (WARNING: deletes database data)
docker compose down -v
```

#### Docker Compose Useful Commands

```bash
# View logs for all services
docker compose logs -f

# View logs for a specific service
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f postgres

# Restart a specific service
docker compose restart backend

# Rebuild and restart services
docker compose up -d --build

# Execute commands in a container
docker compose exec backend alembic upgrade head
docker compose exec postgres psql -U finamente_user -d finamente

# Access backend container shell
docker compose exec backend /bin/bash

# Access PostgreSQL shell
docker compose exec postgres psql -U finamente_user -d finamente
```

---

### 📝 Manual Step-by-Step Installation Guide (Local Installation)

If you prefer to install locally without Docker or the automated scripts don't work for your setup, follow these detailed steps:

#### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/finamente.git
cd finamente
```

#### Step 2: Backend Installation

##### 2.1: Create Python Virtual Environment

**macOS/Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
```

##### 2.2: Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

##### 2.3: Set Up PostgreSQL Database

1. **Create PostgreSQL Database:**
   ```bash
   # Connect to PostgreSQL (as superuser)
   psql -U postgres

   # Create database
   CREATE DATABASE finamente;

   # Create user (optional)
   CREATE USER finamente_user WITH PASSWORD 'your_password';

   # Grant privileges
   GRANT ALL PRIVILEGES ON DATABASE finamente TO finamente_user;
   \q
   ```

2. **Configure Environment Variables:**
   
   Create a `.env` file in the `backend` directory:
   ```bash
   cd backend
   touch .env
   ```

   Add the following content to `.env`:
   ```env
   # Database Configuration
   DATABASE_URL=postgresql://finamente_user:your_password@localhost:5432/finamente

   # JWT Configuration
   SECRET_KEY=your-secret-key-here-change-in-production
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30

   # Application Settings
   DEBUG=True
   ENVIRONMENT=development
   ```

   **Important**: Change all placeholder values, especially `SECRET_KEY`, for production use.

##### 2.4: Run Database Migrations

```bash
# Make sure you're in the backend directory with venv activated
alembic upgrade head
```

This will create all necessary database tables based on the migration files.

##### 2.5: Verify Backend Installation

```bash
# Run tests
pytest

# Start the development server
uvicorn app.main:app --reload
```

The backend API will be available at `http://localhost:8000`

You can access the API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

#### Step 3: Frontend Installation

##### 3.1: Install Node.js Dependencies

Open a new terminal window and navigate to the frontend directory:

```bash
cd frontend
npm install
```

##### 3.2: Configure Frontend Environment

Create a `.env.local` file in the `frontend` directory:

```bash
touch .env.local
```

Add the following content:

```env
# API Configuration
PUBLIC_API_URL=http://localhost:8000
PUBLIC_API_VERSION=v1
```

##### 3.3: Verify Frontend Installation

```bash
# Run tests (optional)
npm test

# Start development server
npm run dev
```

The frontend application will be available at `http://localhost:5173` (default Vite port)

#### Step 4: Verify Complete Installation

1. **Backend Check:**
   - Visit `http://localhost:8000/docs` - You should see the Swagger API documentation
   - Check that the database tables were created successfully

2. **Frontend Check:**
   - Visit `http://localhost:5173` - You should see the Finamente login/registration page
   - Verify that the frontend can communicate with the backend API

3. **Full Stack Test:**
   - Create a new user account through the frontend
   - Log in and verify access to the dashboard
   - Test creating a transaction or wallet

### Troubleshooting

#### Common Issues

**Database Connection Error:**
- Verify PostgreSQL is running: `pg_isready` or `sudo service postgresql status`
- Check database credentials in `.env` file
- Ensure database exists: `psql -U postgres -l | grep finamente`

**Port Already in Use:**
- Backend (8000): Change port in `uvicorn` command: `uvicorn app.main:app --reload --port 8001`
- Frontend (5173): Vite will automatically suggest an alternative port

**Python Module Not Found:**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

**npm Installation Errors:**
- Clear npm cache: `npm cache clean --force`
- Delete `node_modules` and `package-lock.json`, then reinstall
- Ensure Node.js version is 18+: `node --version`

**Migration Errors:**
- Ensure database is empty or backup existing data
- Check Alembic configuration in `alembic.ini`
- Verify `DATABASE_URL` in `.env` is correct

---

## 🐳 Docker Compose Documentation

### Docker Services

The `docker-compose.yml` file defines three main services:

1. **postgres**: PostgreSQL 15 database
   - Port: `5432`
   - Data persisted in Docker volume: `postgres_data`
   - Automatic health checks

2. **backend**: FastAPI backend application
   - Port: `8000`
   - Depends on PostgreSQL service
   - Automatic migrations on startup
   - Hot reload enabled for development

3. **frontend**: SvelteKit frontend application
   - Port: `5173`
   - Depends on backend service
   - Hot reload enabled for development

### Environment Variables

Docker Compose uses environment variables from:
- `.env` file in the project root (for Docker Compose variables)
- Environment variables passed to containers

### Volumes

- **postgres_data**: Persistent PostgreSQL database storage
- **backend_venv**: Python virtual environment (optional, for faster rebuilds)

### Networking

All services communicate through the `finamente-network` bridge network.

### Development vs Production

The current `docker-compose.yml` is configured for **development**:
- Hot reload enabled for backend and frontend
- Debug mode enabled
- Source code mounted as volumes for live editing

For production, you should:
- Disable hot reload
- Use production builds
- Set secure environment variables
- Use proper secrets management
- Configure reverse proxy (nginx, Traefik, etc.)

---

## 📚 System Documentation

### API Documentation

The backend API is fully documented using OpenAPI/Swagger:

- **Interactive Documentation (Swagger UI)**: `http://localhost:8000/docs`
- **Alternative Documentation (ReDoc)**: `http://localhost:8000/redoc`
- **OpenAPI JSON Schema**: `http://localhost:8000/openapi.json`

### Database Schema

The application uses PostgreSQL with the following main entities:

- **Users** - User accounts and settings
- **Wallets** - Financial wallets/accounts
- **Transactions** - Income and expense transactions
- **Categories** - Transaction categorization
- **Credit Cards** - Credit card management
- **Debts** - Debt tracking
- **Investments** - Investment portfolio
- **Budgets** - Budget planning
- **Bills** - Bill management
- **Loans** - Loan tracking
- **Subscriptions** - Subscription management
- **Income Sources** - Income tracking
- **Savings Goals** - Savings goal management
- **Calendar Events** - Financial calendar
- **Reminders** - Financial reminders
- **Wishlist** - Wishlist management

### Architecture

**Backend Architecture:**
- **Framework**: FastAPI (Python)
- **ORM**: SQLAlchemy 2.0+
- **Migrations**: Alembic
- **Authentication**: JWT with bcrypt
- **Validation**: Pydantic v2
- **Database**: PostgreSQL 15+

**Frontend Architecture:**
- **Framework**: SvelteKit 2.0+
- **Language**: TypeScript
- **Styling**: TailwindCSS 3.4+
- **Charts**: Chart.js with Svelte Chart.js
- **State Management**: Svelte Stores
- **HTTP Client**: Axios

### Testing

**Backend Tests:**
```bash
cd backend
pytest
pytest -v  # Verbose output
pytest tests/test_specific_module.py  # Run specific test file
```

**Frontend Tests:**
```bash
cd frontend
npm test
npm run test:ui  # UI test interface
```

---

## 📁 Project Structure

```
finamente/
├── backend/                      # Backend application
│   ├── alembic/                 # Database migrations
│   │   ├── versions/            # Migration files
│   │   └── env.py              # Alembic environment config
│   ├── app/                    # Main application code
│   │   ├── api/                # API routes
│   │   │   └── v1/            # API version 1 endpoints
│   │   ├── models/            # SQLAlchemy database models
│   │   ├── schemas/           # Pydantic schemas for validation
│   │   ├── services/          # Business logic layer
│   │   ├── middleware/        # Custom middleware (auth, etc.)
│   │   ├── utils/             # Utility functions
│   │   ├── config.py          # Application configuration
│   │   ├── database.py        # Database connection
│   │   └── main.py            # FastAPI application entry point
│   ├── tests/                 # Test files
│   ├── requirements.txt       # Python dependencies
│   └── alembic.ini            # Alembic configuration
│
├── frontend/                   # Frontend application
│   ├── src/
│   │   ├── routes/            # SvelteKit routes/pages
│   │   ├── lib/
│   │   │   ├── api/          # API client functions
│   │   │   ├── components/   # Reusable Svelte components
│   │   │   ├── stores/       # Svelte stores for state management
│   │   │   ├── utils/        # Utility functions
│   │   │   └── constants/    # Application constants
│   │   ├── styles/           # Global styles
│   │   └── types/            # TypeScript type definitions
│   ├── package.json          # Node.js dependencies
│   ├── vite.config.ts        # Vite configuration
│   ├── svelte.config.js      # SvelteKit configuration
│   └── tailwind.config.js    # TailwindCSS configuration
│
├── FEATURES_ANALYSIS.md       # Detailed feature analysis document
└── README.md                  # This file
```

### Key Directories Explained

**Backend:**
- `app/models/` - Database models representing tables and relationships
- `app/schemas/` - Request/response validation schemas
- `app/services/` - Business logic separated from API routes
- `app/api/v1/` - REST API endpoint definitions
- `alembic/versions/` - Database migration history

**Frontend:**
- `src/routes/` - Page components organized by route
- `src/lib/components/` - Reusable UI components
- `src/lib/api/` - Functions for API communication
- `src/lib/stores/` - Global state management
- `src/types/` - TypeScript type definitions

---

## 📄 License

This project is licensed under the MIT License.

```
MIT License

Copyright (c) 2025 Finamente

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🤝 Contributing

We welcome contributions! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Code Style

- **Backend**: Follow PEP 8 Python style guide
- **Frontend**: Follow Svelte and TypeScript best practices
- Use meaningful variable and function names
- Add comments for complex logic
- Write tests for new features

---

## 📞 Support & Contact

For support, feature requests, or questions:

- **Issues**: Open an issue on GitHub
- **Email**: support@finamente.com (if applicable)
- **Documentation**: Check the API docs at `/docs` when server is running

---

## 🙏 Acknowledgments

- FastAPI for the amazing web framework
- SvelteKit team for the innovative frontend framework
- All contributors and open-source libraries that made this project possible

---

**Note**: This application is under active development. Features may change, and some functionality may not be fully stable. Always backup your data before updating.
