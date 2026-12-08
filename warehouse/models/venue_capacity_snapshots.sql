CREATE TABLE analytics.venue_capacity_snapshots (
    snapshot_ts      TIMESTAMPTZ   NOT NULL,
    event_id         VARCHAR(32)   NOT NULL,
    venue_id         VARCHAR(32)   NOT NULL,
    venue_capacity   INTEGER       NOT NULL,
    tickets_sold     INTEGER       NOT NULL,
    tickets_scanned  INTEGER       NOT NULL,
    capacity_pct     NUMERIC(5,2)  NOT NULL,
    alert_triggered  BOOLEAN       NOT NULL,   -- capacity_pct >= 90
    PRIMARY KEY (snapshot_ts, event_id)
);
