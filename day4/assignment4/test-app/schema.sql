-- Table the /register form writes to.
CREATE TABLE IF NOT EXISTS registrations (
  id          SERIAL PRIMARY KEY,
  reference   TEXT NOT NULL UNIQUE,
  full_name   TEXT NOT NULL,
  email       TEXT NOT NULL,
  company     TEXT,
  plan        TEXT NOT NULL,
  newsletter  BOOLEAN NOT NULL DEFAULT false,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
