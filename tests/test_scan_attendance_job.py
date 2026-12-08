from etl.jobs.scan_attendance_job import to_attendance_fact
from etl.schemas import TICKET_SCANNED_SCHEMA
from tests.fixtures import DANA, scan


def test_scan_becomes_attendance_row(spark):
    scans = spark.createDataFrame([scan(DANA)], TICKET_SCANNED_SCHEMA)
    row = to_attendance_fact(scans).collect()[0]

    assert row.acct_id == "3f2b9c1e-7a4d-4e8b-9c2f-1a2b3c4d5e6f"
    assert row.attendance_status == "SCANNED"
    assert row.gate == "GATE-A"
    assert row.scanned_at is not None
