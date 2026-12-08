-- "Account Holder" was written with buyer_email by scan_attendance_job and with buyer_account_holder
-- by capacity_snapshot_job. Standardize on account-service's account_holder_name.
BEGIN;

DROP VIEW analytics.fan_reach_by_event;

ALTER TABLE analytics.fan_attendance_fact RENAME COLUMN "Account Holder" TO account_holder_name;

-- SCANNED rows were written with the buyer's email. Null them out, then restore the name from any
-- SOLD_NOT_SCANNED row for the same account. Rows still NULL afterwards need a one-off backfill
-- from tm-ticketing-service ticket_orders.buyer_account_holder.
UPDATE analytics.fan_attendance_fact
SET account_holder_name = NULL
WHERE attendance_status = 'SCANNED';

UPDATE analytics.fan_attendance_fact AS f
SET account_holder_name = s.account_holder_name
FROM (
    SELECT acct_id, MAX(account_holder_name) AS account_holder_name
    FROM analytics.fan_attendance_fact
    WHERE attendance_status = 'SOLD_NOT_SCANNED' AND account_holder_name IS NOT NULL
    GROUP BY acct_id
) AS s
WHERE f.acct_id = s.acct_id AND f.account_holder_name IS NULL;

ALTER TABLE analytics.fan_attendance_fact ALTER COLUMN account_holder_name TYPE VARCHAR(120);

CREATE VIEW analytics.fan_reach_by_event AS
SELECT
    event_id,
    venue_id,
    COUNT(DISTINCT acct_id)            AS unique_accounts,
    COUNT(DISTINCT account_holder_name) AS unique_account_holders,
    SUM(CASE WHEN attendance_status = 'SCANNED' THEN 1 ELSE 0 END) AS scanned_fans
FROM analytics.fan_attendance_fact
GROUP BY event_id, venue_id;

COMMIT;
