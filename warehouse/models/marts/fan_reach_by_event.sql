-- Marketing mart: unique fans reached per event.
CREATE VIEW analytics.fan_reach_by_event AS
SELECT
    event_id,
    venue_id,
    COUNT(DISTINCT acct_id)            AS unique_accounts,
    COUNT(DISTINCT account_holder_name) AS unique_account_holders,
    SUM(CASE WHEN attendance_status = 'SCANNED' THEN 1 ELSE 0 END) AS scanned_fans
FROM analytics.fan_attendance_fact
GROUP BY event_id, venue_id;
