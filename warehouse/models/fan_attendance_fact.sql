-- One row per fan per event: SCANNED (gate scan) or SOLD_NOT_SCANNED (reconciled from sales).
CREATE TABLE analytics.fan_attendance_fact (
    acct_id            VARCHAR(36)  NOT NULL,   -- account_prefix || '-' || id_num
    account_holder_name VARCHAR(120),           -- account-service.accounts.account_holder_name (never email)
    event_id           VARCHAR(32)  NOT NULL,
    venue_id           VARCHAR(32)  NOT NULL,
    seat_section       VARCHAR(16),
    gate               VARCHAR(16),
    scanned_at         TIMESTAMPTZ,
    attendance_status  VARCHAR(20)  NOT NULL
);
