# SmartFix Database Design (PostgreSQL)

## 1. Entity Relationship Diagram (3NF)

```mermaid
erDiagram
    EMPLOYEES ||--o{ ASSETS : owns
    EMPLOYEES ||--o{ SERVICE_REQUESTS : raises
    ENGINEERS ||--o{ SERVICE_REQUESTS : assigned_to
    ASSETS ||--o{ SERVICE_REQUESTS : subject_of
    SERVICE_REQUESTS ||--o{ COMMENTS : has

    EMPLOYEES {
        varchar employee_id PK
        varchar name
        varchar email UK
        varchar department
        varchar password_hash
        timestamp created_at
    }

    ENGINEERS {
        varchar engineer_id PK
        varchar name
        varchar email UK
        varchar specialization
        varchar password_hash
        timestamp created_at
    }

    ASSETS {
        varchar asset_id PK
        varchar asset_type
        varchar employee_id FK
        timestamp created_at
    }

    SERVICE_REQUESTS {
        varchar request_id PK
        varchar employee_id FK
        varchar asset_id FK
        varchar engineer_id FK
        varchar title
        text description
        varchar priority
        varchar status
        text resolution_notes
        timestamp created_at
        timestamp resolved_at
    }

    COMMENTS {
        serial comment_id PK
        varchar request_id FK
        varchar author_id
        varchar author_name
        varchar author_role
        text comment
        timestamp created_at
    }
```

## 2. Normalization to Third Normal Form (3NF)
- **1NF:** All attributes are atomic (no repeating groups or multi-valued columns). Primary keys uniquely identify every row.
- **2NF:** Every non-key attribute is fully functionally dependent on the primary key (no partial dependencies, as all tables use single-column primary keys).
- **3NF:** No transitive dependencies exist. Employee details (`name`, `department`, `email`) live solely in `employees`; Asset details (`asset_type`, `employee_id`) live in `assets`; Engineer details (`name`, `specialization`) live in `engineers`; `service_requests` references them via foreign keys.

## 3. Why PostgreSQL (OLTP) Instead of an OLAP Warehouse
SmartFix is an **Online Transaction Processing (OLTP)** workload characterized by high-frequency, low-latency point lookups, inserts, and updates (creating tickets, assigning engineers, updating statuses, posting comments) requiring strict ACID compliance and row-level locking. PostgreSQL excels at ACID transactions, referential integrity via foreign keys, and B-tree indexed point queries, whereas OLAP warehouses (e.g., BigQuery, Snowflake) are optimized for batch analytical scans over historical data.
