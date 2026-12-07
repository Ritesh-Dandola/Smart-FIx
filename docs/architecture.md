# SmartFix System & Cloud Architecture

## 1. Three-Tier Application Architecture

```mermaid
flowchart TD
    subgraph Client["Presentation Tier (React + Vite + Nginx)"]
        EMP["Employee Browser"]
        ENG["Support Engineer Browser"]
        UI["React SPA (React Router, Axios, Controlled Forms)"]
        EMP --> UI
        ENG --> UI
    end

    subgraph App["Application Tier (Python + FastAPI + Uvicorn)"]
        AUTH["JWT & bcrypt Auth Middleware"]
        ROUTERS["REST API Routers (/auth, /requests, /employees, /engineers, /health)"]
        SVC["Service Layer (Lifecycle Validation, RBAC, Pagination)"]
        ORM["SQLAlchemy ORM & Connection Pool"]
        UI -->|HTTPS / REST / JSON| AUTH
        AUTH --> ROUTERS
        ROUTERS --> SVC
        SVC --> ORM
    end

    subgraph Data["Data Tier (PostgreSQL 16 + Alembic)"]
        DB[("PostgreSQL Database\nEmployees | Engineers | Assets | Service Requests | Comments")]
        ORM -->|SQL / TCP 5432| DB
    end
```

## 2. Cloud Deployment Architecture (Google Cloud Platform)

```mermaid
flowchart LR
    USER["Internet Users (HTTPS)"] --> FB["Firebase Hosting / Cloud CDN\n(React Production Build)"]
    FB -->|API Calls / HTTPS| CR["Google Cloud Run\n(smartfix-backend FastAPI Container)"]
    AR["Artifact Registry\n(Docker Images)"] --> CR
    CR -->|Private VPC / Cloud SQL Proxy| SQL[("Cloud SQL for PostgreSQL\nManaged 3NF Database")]
    CR --> LOG["Cloud Logging & Monitoring\n(Structured JSON Logs + /health)"]
    GHA["GitHub Actions CI/CD"] -->|Build & Push| AR
    GHA -->|Deploy| CR
    GHA -->|Deploy Static Assets| FB
    UP["UptimeRobot"] -->|Poll /health every 5m| CR
```

### Cloud Service Classification (IaaS / PaaS / SaaS)
- **PaaS:** Google Cloud Run (serverless container hosting), Cloud SQL for PostgreSQL (managed database), Firebase Hosting (static web hosting with global CDN).
- **SaaS:** GitHub Actions (CI/CD), UptimeRobot (external uptime monitoring & alerting), Artifact Registry (container image management).
- **Least-Privilege IAM:** Dedicated CI/CD service account with only `roles/run.developer`, `roles/artifactregistry.writer`, and `roles/cloudsql.client`.

## 3. Future Scaling with Kubernetes & Terraform
- **Terraform (IaC):** Provision Cloud SQL instances, VPC networks, IAM service accounts, Artifact Registry repositories, and Cloud Run services declaratively across `dev`, `staging`, and `prod` environments.
- **Kubernetes (GKE):** When SmartFix scales to microservices (e.g., separate Notification Service, Asset Discovery Service, Analytics Worker), GKE provides Horizontal Pod Autoscaling (HPA), service mesh (mTLS), and rolling zero-downtime deployments.
