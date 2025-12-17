-- Migration: Enable Row Level Security on transactions and create policy to allow users to see only their own rows
-- Run as a superuser or DB admin on your Postgres DB

-- Ensure table exists (this SQL snippet assumes a 'transactions' table with a user_id column)
-- CREATE TABLE IF NOT EXISTS transactions (
--   id serial primary key,
--   user_id integer not null,
--   amount_cents integer not null,
--   currency text not null,
--   description text,
--   created_at timestamp with time zone default now()
-- );

-- Enable RLS
ALTER TABLE transactions ENABLE ROW LEVEL SECURITY;

-- Policy: allow users to SELECT/UPDATE/DELETE only rows where transactions.user_id = current_setting('app.current_user_id')::int
-- Note: We'll set the GUC `app.current_user_id` in the DB session from the app before queries (recommended)
CREATE POLICY transactions_per_user_policy ON transactions
  USING (user_id = current_setting('app.current_user_id')::int)
  WITH CHECK (user_id = current_setting('app.current_user_id')::int);

-- Grant privileges to app_role
GRANT SELECT, INSERT, UPDATE, DELETE ON transactions TO app_role;

-- Important: ensure the application sets the session variable before running queries:
-- SET app.current_user_id = '123';
