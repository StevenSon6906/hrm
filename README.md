# Human Resource Management System (HRM)

Full-stack Human Resource Management portal built with **Python (FastAPI)**, **React (Vite)**, and **MySQL 8.0**, containerized with **Docker Compose** and served behind **Nginx**.

## Core Features

- **Role-Based Access Control (RBAC):** JWT authentication with distinct workspaces for **Admin**, **HR**, and **Employee**.
- **Employee Directory & Time Tracking:** Staff profiles, department filtering, work schedule assignment, and daily check-in / check-out attendance logging.
- **Leave & Absence Management:** Submission and multi-step approval workflow (Department Manager -> HR) for vacations, sick leaves, and business trips with overlap validation and automatic vacation balance deduction.
- **Recruitment Pipeline:** Vacancy publishing, candidate registration, and stage transitions (`new` -> `interview` -> `offer` -> `hired` / `rejected`).
- **HR Document Generation:** Automated creation of employment contracts, hiring orders, vacation orders, and business trip orders.
- **Payroll & Analytical Reports:** Monthly salary calculation (fixed salary or hourly rate based on logged hours) and 3 analytical reports:
  1. Employee headcount by department.
  2. Monthly and overall payroll expenses by department.
  3. Leave, sick leave, and business trip statistics.
- **Admin Panel:** Management of departments, positions, salary rates, and user roles.

---

## Quick Start (Docker)

1. Create the environment file from the template:
   ```bash
   cp deploy/.env.example deploy/.env
   ```

2. Build and start all containers (`db`, `api`, `ui`):
   ```bash
   docker compose -f deploy/docker-compose.yml up --build -d
   ```

3. Check container status:
   ```bash
   docker compose -f deploy/docker-compose.yml ps
   ```

4. Stop the application:
   ```bash
   docker compose -f deploy/docker-compose.yml down
   # Add -v to remove the MySQL volume and reset demo data:
   docker compose -f deploy/docker-compose.yml down -v
   ```

### Service URLs

| Service | URL |
| :--- | :--- |
| Web UI (React + Nginx) | http://localhost:8080 |
| REST API Swagger Docs | http://localhost:8000/docs |

### Demo Accounts

On first startup, the backend automatically initializes database tables, roles, departments, positions, and sample employee records:

| Role | Email | Password |
| :--- | :--- | :--- |
| Admin | `admin.demo@example.com` | `Admin123!` |
| HR Manager | `hr.demo@example.com` | `HrDemo123!` |
| Employee (Fixed Salary) | `employee.demo@example.com` | `EmpDemo123!` |
| Employee (Hourly Rate) | `support.demo@example.com` | `EmpDemo123!` |

---

## Local Development (Without Docker for API & UI)

1. Start only MySQL in Docker:
   ```bash
   cp -n deploy/.env.example deploy/.env
   docker compose -f deploy/docker-compose.yml up -d db
   ```

2. Run the FastAPI backend (`http://localhost:8000`):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r api/requirements.txt
   cd api
   uvicorn app.main:app --reload
   ```

3. Run the React frontend (`http://localhost:5173`):
   ```bash
   cd ui
   npm install
   npm run dev
   ```

---

## Project Structure

```text
hrm/
├── api/                        # FastAPI backend (Python 3.11+)
│   ├── alembic/                # Database migrations setup
│   ├── app/
│   │   ├── domain/             # Enums, Repository interfaces, and GoF patterns
│   │   ├── application/        # Business services, Pydantic schemas, and HRMFacade
│   │   ├── infrastructure/     # MySQL config, SQLAlchemy models, repositories, JWT & seed
│   │   ├── routers/            # REST API controllers
│   │   └── main.py             # FastAPI entry point and lifespan initialization
│   ├── tests/                  # Unit tests (pytest)
│   └── requirements.txt
├── ui/                         # React + Vite frontend
│   └── src/
│       ├── api/                # Axios HTTP client with JWT interceptor
│       ├── auth/               # AuthContext and RequireRole route guards
│       ├── components/         # Shared Layout and navigation
│       ├── features/           # Admin, Cabinet, HR, and Reports pages
│       └── utils/              # Date and data formatters
├── deploy/                     # Docker & Nginx deployment configs
│   ├── docker-compose.yml
│   ├── api.Dockerfile
│   ├── ui.Dockerfile
│   ├── nginx.conf
│   └── .env.example
├── docs/                       # Use Case, ER, and UML Class diagrams (.mmd)
└── README.md
```

---

## Architecture & Design Patterns

The backend follows a layered architecture (`domain`, `application`, `infrastructure`, `routers`) adhering to **SOLID** and **GRASP** principles, using the **Repository** pattern (`IRepository` / `SqlAlchemyRepository`) for data access isolation and **7 interacting GoF design patterns**:

| Pattern | Category | Location | Responsibility |
| :--- | :--- | :--- | :--- |
| **Facade** | Structural | `api/app/application/hrm_facade.py` | Unified entry point coordinating services and domain patterns for REST routers. |
| **State** | Behavioral | `api/app/domain/patterns/state.py` | Enforces valid lifecycle transitions for `LeaveRequest` and recruitment `Candidate`. |
| **Chain of Responsibility** | Behavioral | `api/app/domain/patterns/chain.py` | Routes leave approvals sequentially (`DepartmentManagerHandler` -> `HRManagerHandler`). |
| **Observer** | Behavioral | `api/app/domain/patterns/observer.py` | Publishes in-memory notifications on leave transitions and recruitment stage changes. |
| **Factory Method** | Creational | `api/app/domain/patterns/factory.py` | Creates contracts, hiring orders, vacation orders, and business trip orders. |
| **Strategy** | Behavioral | `api/app/domain/patterns/strategy.py` | Switches payroll calculation algorithms between fixed salary and hourly rates. |
| **Builder** | Creational | `api/app/domain/patterns/builder.py` | Constructs filtered analytical reports (headcount, payroll costs, leaves). |

---

## Running Tests

```bash
cd api
python -m pytest -v
```



