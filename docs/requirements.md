# SmartFix – Enterprise IT Asset & Service Request Management System

## 1. Problem Statement
A multinational IT organization with 5,000+ employees across Software Development, Human Resources, Finance, Administration, and Technical Support relies on emails, phone calls, and spreadsheets to manage IT asset issues (laptops, desktops, monitors, printers, networking devices). SmartFix replaces this manual process with a centralized, secure, containerized web application.

## 2. Stakeholders
- **Employees (Customer Role):** Raise, track, edit (while Open), and comment on their own service requests.
- **Support Engineers (Agent Role):** View all requests, filter/prioritize, assign requests, transition lifecycle statuses, add resolution notes/comments, and delete invalid Open requests.
- **IT Management / Operations:** Monitor system health, request status distribution, and SLA resolution metrics.

## 3. Functional Requirements
| Req ID | Role | Requirement |
| --- | --- | --- |
| R001 | Employee | Register an account with Employee ID, Name, Email, Department, and Password |
| R002 | Employee / Engineer | Authenticate securely using email/password and receive a JWT access token |
| R003 | Employee | Raise a new service request with Asset Type, Asset ID, Issue Title (5–100 chars), Description (10–500 chars), and Priority |
| R004 | Employee | Track the status and activity of own service requests |
| R005 | Employee | Edit own service request details while status is `Open` |
| R006 | Employee / Engineer | Add and view comments on authorized service requests |
| R007 | Support Engineer | View all service requests with pagination, sorting, and filtering by status and priority |
| R008 | Support Engineer | Assign a service request to a support engineer |
| R009 | Support Engineer | Transition request status along the valid lifecycle (`Open -> Assigned -> In Progress -> Resolved -> Closed`) |
| R010 | Support Engineer | Delete an `Open` service request |
| R011 | System | Enforce role-based access control (RBAC) on all backend APIs |
| R012 | Operations | Expose `/health` endpoint verifying application and PostgreSQL database connectivity |

## 4. Non-Functional Requirements
- **Security:** Passwords hashed with `bcrypt`; stateless JWT authentication; secrets via environment variables; CORS restricted to configured origins.
- **Performance & Scalability:** Connection pooling in SQLAlchemy; indexed PostgreSQL queries; paginated API responses.
- **Reliability & Persistence:** PostgreSQL 3NF relational database with Alembic migrations and Docker persistent volumes.
- **Maintainability & Quality:** Automated tests (`pytest` >= 70% coverage, `Vitest`), linting (`Ruff`, `ESLint`), and CI/CD via GitHub Actions.
- **Observability:** Structured JSON logging for HTTP requests (method, path, status, duration) excluding sensitive credentials.

## 5. User Stories & Acceptance Criteria
| User Story ID | User Story | Acceptance Criteria |
| --- | --- | --- |
| US001 | As an employee, I want to register an account so I can access SmartFix. | Account is created with hashed password; duplicate email returns `409 Conflict`. |
| US002 | As a user, I want to log in with my credentials so I can access my dashboard. | Valid login returns JWT Bearer token and role; invalid credentials return `401 Unauthorized`. |
| US003 | As an employee, I want to raise a service request for my IT asset. | Unique Request ID (`SRxxx`) is generated; default status is `Open`; invalid inputs are rejected (`422`). |
| US004 | As an employee, I want to track my service requests on a dashboard. | Only the logged-in employee's requests and their current statuses are displayed. |
| US005 | As an employee, I want to edit my open request if I need to clarify details. | Editing own `Open` request succeeds; editing another user's request returns `403 Forbidden`. |
| US006 | As a support engineer, I want to view all requests filtered by priority and status. | Paginated, sorted, and filtered list of all requests is returned. |
| US007 | As a support engineer, I want to assign a request to an engineer. | `engineer_id` is recorded and `Open` status transitions to `Assigned`. |
| US008 | As a support engineer, I want to update request status through the lifecycle. | Valid transitions succeed; invalid transitions (e.g. `Open -> Closed`) return `409 Conflict`. |
| US009 | As an employee or engineer, I want to comment on a request. | Comment is persisted with author identity and timestamp; unauthorized users get `403 Forbidden`. |
| US010 | As a support engineer, I want to delete an invalid Open request. | `Open` request is deleted (`204 No Content`); non-Open requests or employee attempts are rejected. |
| US011 | As an administrator, I want health checks and structured logs. | `GET /health` returns `200 OK` when DB is up and `503 Service Unavailable` when DB is down. |
| US012 | As a developer, I want automated CI/CD so broken code never reaches production. | Pipeline halts build and deployment if linting or tests fail. |
