-- SmartFix Normalized PostgreSQL Schema (3NF)

CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    department VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS engineers (
    engineer_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    specialization VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS assets (
    asset_id VARCHAR(30) PRIMARY KEY,
    asset_type VARCHAR(50) NOT NULL CHECK (asset_type IN ('Laptop', 'Desktop', 'Monitor', 'Printer', 'Networking')),
    employee_id VARCHAR(20) NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS service_requests (
    request_id VARCHAR(20) PRIMARY KEY,
    employee_id VARCHAR(20) NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    asset_id VARCHAR(30) NOT NULL REFERENCES assets(asset_id) ON DELETE RESTRICT,
    engineer_id VARCHAR(20) NULL REFERENCES engineers(engineer_id) ON DELETE SET NULL,
    title VARCHAR(100) NOT NULL CHECK (char_length(title) >= 5),
    description TEXT NOT NULL CHECK (char_length(description) >= 10 AND char_length(description) <= 500),
    priority VARCHAR(20) NOT NULL CHECK (priority IN ('Low', 'Medium', 'High', 'Critical')),
    status VARCHAR(20) NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'Assigned', 'In Progress', 'Resolved', 'Closed')),
    resolution_notes TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ NULL
);

CREATE TABLE IF NOT EXISTS comments (
    comment_id SERIAL PRIMARY KEY,
    request_id VARCHAR(20) NOT NULL REFERENCES service_requests(request_id) ON DELETE CASCADE,
    author_id VARCHAR(20) NOT NULL,
    author_name VARCHAR(100) NOT NULL,
    author_role VARCHAR(20) NOT NULL CHECK (author_role IN ('Employee', 'Engineer')),
    comment TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for frequently executed queries
CREATE INDEX IF NOT EXISTS idx_requests_employee_id ON service_requests(employee_id);
CREATE INDEX IF NOT EXISTS idx_requests_engineer_id ON service_requests(engineer_id);
CREATE INDEX IF NOT EXISTS idx_requests_status_priority ON service_requests(status, priority);
CREATE INDEX IF NOT EXISTS idx_requests_created_at ON service_requests(created_at);
CREATE INDEX IF NOT EXISTS idx_comments_request_id ON comments(request_id);
