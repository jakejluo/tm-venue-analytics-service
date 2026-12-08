from datetime import datetime, timezone

from etl.alerts import capacity_alert_message
from etl.jobs.capacity_snapshot_job import sales_orders_frame, to_capacity_snapshot, to_unscanned_attendance
from etl.jobs.scan_attendance_job import to_attendance_fact
from etl.schemas import TICKET_SCANNED_SCHEMA
from tests.fixtures import DANA, LUIS, sales, scan

NOW = datetime(2026, 12, 12, 0, 45, tzinfo=timezone.utc)


def attendance(spark, *fans):
    return to_attendance_fact(spark.createDataFrame([scan(f) for f in fans], TICKET_SCANNED_SCHEMA))


def test_capacity_pct_and_90_percent_alert(spark):
    venues = spark.createDataFrame([("VEN-MSG", 2)], ["venue_id", "venue_capacity"])
    snapshot = to_capacity_snapshot(attendance(spark, DANA, LUIS), venues, sales(DANA, LUIS), NOW).collect()[0]

    assert snapshot.tickets_scanned == 2
    assert snapshot.capacity_pct == 100.0
    assert snapshot.alert_triggered is True


def test_no_alert_below_threshold(spark):
    venues = spark.createDataFrame([("VEN-MSG", 20)], ["venue_id", "venue_capacity"])
    snapshot = to_capacity_snapshot(attendance(spark, DANA), venues, sales(DANA), NOW).collect()[0]

    assert snapshot.capacity_pct == 5.0
    assert snapshot.alert_triggered is False
    assert capacity_alert_message("VEN-MSG", "EVT-2026-MSG-0412", 89.9) is None


def test_unscanned_buyers_are_reconciled(spark):
    orders = sales_orders_frame(spark, sales(DANA, LUIS))
    rows = to_unscanned_attendance(orders, attendance(spark, DANA)).collect()

    assert [r.acct_id for r in rows] == ["8c1d2e3f-4a5b-4c6d-8e7f-90a1b2c3d4e5"]
    assert rows[0].attendance_status == "SOLD_NOT_SCANNED"
