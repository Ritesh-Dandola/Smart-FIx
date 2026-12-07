# SmartFix – Enterprise IT Asset & Service Request Management System

SmartFix is a full-stack, containerized enterprise IT service request management application built with **React + Vite**, **FastAPI**, **SQLAlchemy + Alembic**, and **PostgreSQL**, secured with **JWT & bcrypt**, tested with **pytest** and **Vitest**, and automated via **GitHub Actions**.

## Project Structure
```text
FDE-Capstone/
├── .github/workflows/ci-cd.yml   # Automated CI/CD pipeline (lint, test, build, deploy)
├── backend/
│   ├── alembic/                  # Database migrations (0001 initial, 0002 resolution_notes)
│   ├── app/
│   │   ├── routers/              # auth, requests, users, health
│   │   ├── services/             # Business logic, RBAC, lifecycle state machine
│   │   ├── auth.py               # JWT & bcrypt authentication
│   │   ├── config.py             # Environment settings
│   │   ├── database.py           # SQLAlchemy engine & pooling
│   │   ├── logging_config.py     # Structured JSON request logging
│   │   ├── main.py               # FastAPI entrypoint & CORS
│   │   ├── models.py             # 3NF ORM models
│   │   ├── schemas.py            # Pydantic validation schemas
│   │   └── seed.py               # Seeds 20 employees, 5 engineers, 50 requests, 35 comments
│   ├── postman/                  # Postman API collection
│   ├── tests/                    # pytest + FastAPI TestClient suite (TC01-TC15)
│   └── Dockerfile
├── database/
│   ├── schema.sql                # Normalized PostgreSQL DDL
│   └── queries.sql               # Required analytical & transactional SQL queries (Q1-Q10)
├── docs/
│   ├── architecture.md           # 3-tier & Cloud deployment diagrams + K8s/Terraform notes
│   ├── database_design.md        # ER diagram, 3NF, OLTP vs OLAP
│   ├── deployment.md             # Cloud deployment & monitoring guide
│   ├── requirements.md           # Functional/non-functional requirements & 12 user stories
│   ├── troubleshooting.md        # Common issues & resolutions
│   └── wireframes.md             # UI wireframes
├── frontend/
│   ├── src/
│   │   ├── api/                  # Axios client with JWT interceptor
│   │   ├── components/           # Navbar, ProtectedRoute, Badges, StatusDonutChart
│   │   ├── context/              # AuthContext
│   │   ├── pages/                # Login, Register, Dashboards, Request CRUD & Details
│   │   └── tests/                # Vitest + React Testing Library tests (TC16-TC18)
│   ├── Dockerfile                # Multi-stage Node + Nginx build
│   └── nginx.conf
└── docker-compose.yml            # Orchestrates smartfix-db, smartfix-backend, smartfix-frontend
```

## Quick Start (Docker Compose)
```bash
docker compose up --build -d
```
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **Swagger UI:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

## Local Development Setup
### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Default Seed Credentials
- **Employee:** `rahul.sharma@smartfix.com` / `SmartFix@2026`
- **Support Engineer:** `eng201@smartfix.com` / `SmartFix@2026`

## Running Tests & Quality Checks
```bash
# Backend
cd backend
ruff check .
pytest --cov=app --cov-report=term-missing

# Frontend
cd frontend
npm run lint
npm test
```
