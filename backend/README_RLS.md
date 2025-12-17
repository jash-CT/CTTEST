PostgreSQL Row-Level Security (RLS) and deployment notes

This project includes sample SQL migrations in `migrations/` to help harden the database.

Key recommendations for RLS deployment

- Create a dedicated DB role for the application (least privilege). Use secret manager for credentials.
- Use session-local variables (GUCs) to set the current application user id for the DB session, e.g. `SET app.current_user_id = '123'`.
  - Before each request, the application should run a short `SET` command on the DB connection (or use PgDriver connection parameter) to set the GUC to the authenticated user's id. This ensures RLS policies can rely on server-side enforcement.
- Example policy in `migrations/002_row_level_security_transactions.sql` uses `current_setting('app.current_user_id')`.
- Enable `pgaudit` and configure `pgaudit.log = 'read, write, ddl'` in `postgresql.conf` for audit logging of DML/DDL.
- Make sure to disable any unused extensions and to have proper backup encryption and rotation.

Applying migrations

- These SQL files are examples. Use your migration tooling (Alembic, Flyway, etc.) to apply them in the correct order.
- Do not run the sample SQL as-is on production without reviewing and replacing placeholders (database names, passwords, roles).

Setting the session user ID from the app

When using connection pooling (pgbouncer), you must ensure the pool supports session variables or use a connection-per-request approach for security-sensitive apps. Alternatively use `SET LOCAL` within a transaction.

Example in Python (psycopg / SQLAlchemy):

from sqlalchemy import text
with engine.begin() as conn:
    conn.execute(text("SET LOCAL app.current_user_id = :uid"), {"uid": user_id})
    # run protected queries here

Security notes

- RLS is defense-in-depth; still validate ownership at application level (parameterized WHERE clauses) as an additional check.
- Test RLS thoroughly: attempt cross-user queries, privilege escalation attempts, and test revoked credentials.
