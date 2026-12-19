# SmartFix – Enterprise IT Asset & Service Request Management System

SmartFix is a full-stack, containerized web application for managing enterprise IT assets and employee service requests. It replaces manual email, phone, and spreadsheet tracking with a centralized system featuring role-based access control (Employees and Support Engineers), a validated ticket lifecycle, persistent relational storage, automated testing, and CI/CD.

---

## Features

- **JWT Authentication & Role-Based Access Control (RBAC):**
  - Employee self-registration (`POST /auth/register`) and unified login (`POST /auth/login`) for Employees and Support Engineers.
  - Password hashing with `bcrypt` and stateless JWT Bearer authentication via `PyJWT`.
  - Backend-enforced authorization: Employees can only view, edit (while `Open`), and comment on their own requests; Support Engineers can view all requests, assign engineers, transition statuses, add resolution notes, and delete `Open` requests.
- **Service Request Lifecycle Management:**
  - Sequential request IDs (`SR101+`) linked to normalized IT asset records (`Laptop`, `Desktop`, `Monitor`, `Printer`, `Networking`).
  - Strict state-machine validation: `Open -> Assigned -> In Progress -> Resolved -> Closed` (invalid transitions return `409 Conflict`).
  - Request commenting thread (`POST /requests/{id}/comments`, `GET /requests/{id}/comments`) and `resolved_at` timestamp tracking.
- **Pagination, Filtering & Sorting:**
  - Server-side pagination (`page`, `limit`), sorting (`sort_by`, `order`), and filtering (`status`, `priority`, `search`) on `GET /requests`.
- **Responsive React SPA:**
  - Client-side routing (`react-router-dom`) across Login, Register, Employee Dashboard, Support Engineer Dashboard (with SVG status distribution donut chart and system status panel), Request List, Create Request (with client-side field validation), Request Detail, and Update Request pages.
- **Database Migrations & Seeding:**
  - SQLAlchemy 2.0 ORM with Alembic migrations (`0001_initial_schema`, `0002_add_resolution_notes`) and an idempotent seed script (`20` employees, `5` support engineers, `20` assets, `50` service requests, `35` comments).
- **Observability & Operations:**
  - Pure ASGI structured JSON request logging middleware (method, path, status code, duration) without logging credentials or tokens.
  - Health check endpoint (`GET /health`) returning `200 OK` when the database is reachable and `503 Service Unavailable` otherwise.
  - Docker Compose orchestration (`smartfix-db`, `smartfix-backend`, `smartfix-frontend`) and GitHub Actions CI/CD workflow.

---

## Tech Stack

### Backend (`backend/requirements.txt`, `backend/pyproject.toml`)
- **Language:** Python 3.12+
- **Framework & Server:** FastAPI (`0.115.6`), Uvicorn (`0.34.0`)
- **ORM & Migrations:** SQLAlchemy (`2.0.37`), Alembic (`1.14.1`), `psycopg2-binary` (`2.9.10`)
- **Validation & Settings:** Pydantic (`2.10.4`), `pydantic-settings` (`2.7.1`), `email-validator` (`2.2.0`), `python-dotenv` (`1.0.1`)
- **Security:** `bcrypt` (`4.2.1`), `PyJWT` (`2.10.1`)
- **Testing & Linting:** `pytest` (`8.3.4`), `pytest-cov` (`6.0.0`), `httpx` (`0.28.1`), `ruff` (`0.9.2`)

### Frontend (`frontend/package.json`)
- **Language & Build Tool:** JavaScript (ES Modules), Vite (`5.4.x`)
- **UI & Routing:** React (`18.3.1`), React DOM (`18.3.1`), React Router DOM (`6.28.1`)
- **HTTP Client:** Axios (`1.7.9`)
- **Testing & Linting:** Vitest (`2.1.8`), React Testing Library (`16.1.0`), `@testing-library/jest-dom` (`6.6.3`), `@testing-library/user-event` (`14.5.2`), `jsdom` (`25.0.1`), ESLint (`9.17.0`)

### Database, Containers & CI/CD
- **Database:** PostgreSQL 16 (`postgres:16-alpine` in Docker; SQLite supported for local/test runs)
- **Containerization & Web Server:** Docker, Docker Compose, Nginx (`nginx:alpine`)
- **CI/CD:** GitHub Actions (`.github/workflows/ci-cd.yml`)

---

## Project Structure

```text
FDE-Capstone/
├── .github/
│   └── workflows/
│       └── ci-cd.yml                     # CI/CD: Ruff, pytest (>=70% cov), ESLint, Vitest, Docker build, optional GCP deploy
├── backend/
│   ├── alembic/
│   │   ├── versions/                     # 0001_initial_schema.py, 0002_add_resolution_notes.py
│   │   └── env.py
│   ├── app/
│   │   ├── routers/                      # auth.py, health.py, requests.py, users.py
│   │   ├── services/                     # request_service.py (RBAC, lifecycle, pagination, stats)
│   │   ├── auth.py                       # bcrypt & JWT helpers, auth dependencies
│   │   ├── config.py                     # Pydantic BaseSettings
│   │   ├── database.py                   # SQLAlchemy engine, pooling, SessionLocal
│   │   ├── logging_config.py             # Structured JSON request logging middleware
│   │   ├── main.py                       # FastAPI app entrypoint & CORS
│   │   ├── models.py                     # Employee, Engineer, Asset, ServiceRequest, Comment
│   │   ├── schemas.py                    # Request/response Pydantic models
│   │   └── seed.py                       # Seeds sample employees, engineers, assets, requests, comments
│   ├── postman/
│   │   └── SmartFix.postman_collection.json
│   ├── tests/
│   │   ├── conftest.py                   # In-memory SQLite TestClient fixture
│   │   └── test_api.py                   # API & RBAC test suite (TC01–TC15)
│   ├── .env.example
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── requirements.txt
├── database/
│   ├── schema.sql                        # Normalized 3NF PostgreSQL DDL & indexes
│   └── queries.sql                       # Analytical & transactional SQL queries (Q1–Q10)
├── docs/
│   ├── api_verification_results.md       # Recorded live API & Swagger verification
│   ├── architecture.md                   # 3-tier & cloud architecture diagrams
│   ├── database_design.md                # ER diagram, 3NF, OLTP vs. OLAP notes
│   ├── deployment.md                     # Free-tier & GCP deployment guides
│   ├── requirements.md                   # Functional/non-functional requirements & user stories
│   ├── sql_execution_results.md          # Recorded SQL query outputs (Q1–Q10)
│   ├── troubleshooting.md                # Common issues & resolutions
│   └── wireframes.md                     # UI wireframes
├── frontend/
│   ├── src/
│   │   ├── api/client.js                 # Axios instance with JWT Bearer interceptor
│   │   ├── components/                   # Badges.jsx, Navbar.jsx, ProtectedRoute.jsx, StatusDonutChart.jsx
│   │   ├── context/AuthContext.jsx       # Auth state & localStorage persistence
│   │   ├── pages/                        # Login, Register, Dashboards, Request CRUD & Details
│   │   ├── styles/index.css              # Responsive CSS styles
│   │   ├── tests/                        # setup.js, App.test.jsx (TC16–TC18)
│   │   ├── App.jsx                       # Route definitions
│   │   └── main.jsx                      # React entrypoint
│   ├── .env.example
│   ├── Dockerfile                        # Multi-stage Node build + Nginx server
│   ├── eslint.config.js
│   ├── index.html
│   ├── nginx.conf                        # SPA fallback routing
│   ├── package.json
│   └── vite.config.js
├── .gitignore
├── docker-compose.yml                    # Orchestrates smartfix-db, smartfix-backend, smartfix-frontend
└── README.md
```

---

## Prerequisites & Installation

### Prerequisites
- **Python** 3.12+ (tested on 3.13)
- **Node.js** 20+ and **npm**
- **Git**
- *(Optional)* **Docker** & **Docker Compose** (for containerized setup)
- *(Optional)* **PostgreSQL 16** (if running locally against PostgreSQL instead of the default SQLite fallback)

### 1. Clone the Repository
```bash
git clone https://github.com/Ritesh-Dandola/Smart-FIx.git
cd Smart-FIx
```

### 2. Backend Setup
**Windows (PowerShell):**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

> **Note:** `backend/.env.example` defaults `DATABASE_URL` to PostgreSQL (`postgresql+psycopg2://smartfix:smartfix_pass@localhost:5432/smartfix_db`). If you do not have a local PostgreSQL server running, either omit `.env` or set `DATABASE_URL=sqlite:///./smartfix.db` in `backend/.env` (the default in `backend/app/config.py`).

Run database migrations and seed sample data:
```bash
alembic upgrade head
python -m app.seed
```

### 3. Frontend Setup
```bash
cd ../frontend
npm install
```
Create `frontend/.env` from the example file:
```bash
cp .env.example .env   # PowerShell: Copy-Item .env.example .env
```

---

## Configuration

### Backend Environment Variables (`backend/.env.example` / `backend/app/config.py`)
| Variable | Default (`config.py`) | Description |
| :--- | :--- | :--- |
| `DATABASE_URL` | `sqlite:///./smartfix.db` | SQLAlchemy connection string (PostgreSQL in `.env.example` and Docker) |
| `JWT_SECRET_KEY` | `dev-secret-key-change-in-production` | Secret key used to sign/verify HS256 JWT tokens (set a strong random value in production) |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT expiration duration in minutes |
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:3000` | Comma-separated allowed CORS origins |
| `APP_VERSION` | `1.1.0` | Application version reported by `/` and `/health` |
| `ENVIRONMENT` | `development` | Runtime environment label |

### Frontend Environment Variables (`frontend/.env.example`)
| Variable | Default (`client.js`) | Description |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Base URL of the FastAPI backend |

### Docker Compose Variables (`docker-compose.yml`)
| Variable | Default | Description |
| :--- | :--- | :--- |
| `POSTGRES_USER` | `smartfix` | PostgreSQL database user |
| `POSTGRES_PASSWORD` | `smartfix_pass` | PostgreSQL database password |
| `POSTGRES_DB` | `smartfix_db` | PostgreSQL database name |
| `JWT_SECRET_KEY` | `smartfix-docker-secret-key` | JWT secret passed to `smartfix-backend` |

---

## Usage

### Option 1: Run Locally (Development)
Start the FastAPI backend (from `backend/` with `.venv` active):
```bash
uvicorn app.main:app --reload --port 8000
```
Start the React frontend in a second terminal (from `frontend/`):
```bash
npm run dev
```
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **Swagger UI:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

### Option 2: Run with Docker Compose
From the repository root:
```bash
docker compose up --build -d
```
This starts `smartfix-db` (PostgreSQL 16 with persistent volume `smartfix_pgdata`), `smartfix-backend` (runs `alembic upgrade head`, `python -m app.seed`, and `uvicorn` on port `8000`), and `smartfix-frontend` (Nginx serving the production build on port `3000`).
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000

Stop containers:
```bash
docker compose down
```

### Default Seeded Credentials (`backend/app/seed.py`)
- **Employee:** `rahul.sharma@smartfix.com` / `SmartFix@2026`
- **Support Engineer:** `eng201@smartfix.com` / `SmartFix@2026`

### API Example (`curl`)
```bash
# 1. Login and retrieve JWT access token
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"rahul.sharma@smartfix.com","password":"SmartFix@2026"}'

# 2. Create a service request (replace <TOKEN> with access_token)
curl -X POST http://localhost:8000/requests \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <TOKEN>" \
  -d '{
    "asset_type": "Laptop",
    "asset_id": "LAP2045",
    "title": "Laptop overheating",
    "description": "Laptop shuts down automatically after 20 minutes of usage.",
    "priority": "High"
  }'

# 3. Check API & database health
curl http://localhost:8000/health
```

### Running Tests & Linters
**Backend (from `backend/`):**
```bash
ruff check .
pytest -v --cov=app --cov-report=term-missing --cov-fail-under=70
```

**Frontend (from `frontend/`):**
```bash
npm run lint
npm test
npm run build
```

---

## Contributing & License

### Contributing
1. Fork the repository and create a feature branch (`git checkout -b feature/your-feature`).
2. Ensure backend checks (`ruff check .` and `pytest`) and frontend checks (`npm run lint`, `npm test`, `npm run build`) pass.
3. Commit your changes with clear messages and open a Pull Request against `main`.

### License
This project does not currently include a `LICENSE` file. Add an open-source license (such as [MIT](https://opensource.org/licenses/MIT)) if you plan to distribute it publicly.
