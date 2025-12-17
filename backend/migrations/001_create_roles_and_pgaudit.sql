-- Migration: Create roles and enable pgaudit (example)
-- Run as a superuser on the Postgres instance.

-- 1) Create a read-only audit role and an application role with least privilege
CREATE ROLE audit_role NOINHERIT;
CREATE ROLE app_role LOGIN PASSWORD 'changeme';

-- 2) Grant privileges - schema migrations should be explicit in real deployments
GRANT CONNECT ON DATABASE mydb TO app_role;
GRANT USAGE ON SCHEMA public TO app_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_role;

-- 3) Install and enable pgaudit (requires pg extension available)
-- CREATE EXTENSION IF NOT EXISTS pgaudit;

-- pgaudit configuration is typically set in postgresql.conf:
-- pgaudit.log = 'read, write, ddl'

-- NOTE: Replace 'mydb' and passwords with production-safe values and use a secret manager.
