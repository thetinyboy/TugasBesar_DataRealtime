CREATE TABLE IF NOT EXISTS poll (
  poll_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  run_id text NOT NULL, started_at timestamptz NOT NULL,
  received_at timestamptz, status text NOT NULL,
  n_received int NOT NULL DEFAULT 0, n_new int NOT NULL DEFAULT 0,
  n_duplicate int NOT NULL DEFAULT 0, n_invalid int NOT NULL DEFAULT 0,
  n_filtered int NOT NULL DEFAULT 0, error_message text
);
CREATE TABLE IF NOT EXISTS quake (event_id text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS quake_version (
  event_id text REFERENCES quake(event_id),
  updated_at timestamptz NOT NULL, event_time timestamptz NOT NULL,
  place text, mag numeric, depth_km numeric NOT NULL,
  lon numeric NOT NULL CHECK (lon BETWEEN -180 AND 180),
  lat numeric NOT NULL CHECK (lat BETWEEN -90 AND 90),
  review_status text, first_poll_id bigint NOT NULL REFERENCES poll,
  PRIMARY KEY (event_id, updated_at)
);
CREATE INDEX IF NOT EXISTS quake_version_event_time_idx ON quake_version(event_time);
CREATE OR REPLACE VIEW latest_quake AS
SELECT DISTINCT ON (event_id) *
FROM quake_version
ORDER BY event_id, updated_at DESC;
