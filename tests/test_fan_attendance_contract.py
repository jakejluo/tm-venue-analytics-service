"""Contract tests: every writer of fan_attendance_fact agrees on columns and on account_holder_name semantics."""
import re
from pathlib import Path

from etl.contract import FAN_ATTENDANCE_COLUMNS
from etl.jobs.capacity_snapshot_job import sales_orders_frame, to_unscanned_attendance
from etl.jobs.scan_attendance_job import to_attendance_fact
from etl.schemas import TICKET_SCANNED_SCHEMA
from tests.fixtures import DANA, LUIS, sales, scan

DDL = Path(__file__).resolve().parents[1] / "warehouse/models/fan_attendance_fact.sql"
PARTNER_LINKED = {**LUIS, "buyer_email": None}


def ddl_columns() -> tuple[str, ...]:
    sql = "\n".join(line for line in DDL.read_text().splitlines() if not line.lstrip().startswith("--"))
    body = sql.split("(", 1)[1].rsplit(")", 1)[0]
    return tuple(re.match(r'\s*("[^"]+"|\w+)', line).group(1) for line in body.splitlines() if line.strip())


def scanned_rows(spark, *fans):
    return to_attendance_fact(spark.createDataFrame([scan(f) for f in fans], TICKET_SCANNED_SCHEMA))


def test_both_writers_match_warehouse_ddl(spark):
    unscanned = to_unscanned_attendance(sales_orders_frame(spark, sales(DANA, LUIS)), scanned_rows(spark, DANA))

    assert ddl_columns() == FAN_ATTENDANCE_COLUMNS
    assert tuple(scanned_rows(spark, DANA).columns) == FAN_ATTENDANCE_COLUMNS
    assert tuple(unscanned.columns) == FAN_ATTENDANCE_COLUMNS


def test_scanned_row_carries_holder_name_not_email(spark):
    row = scanned_rows(spark, DANA).collect()[0]

    assert row.account_holder_name == "Dana Whitfield"
    assert "@" not in row.account_holder_name


def test_both_writers_agree_on_holder_for_same_account(spark):
    scanned = scanned_rows(spark, DANA)
    unscanned = to_unscanned_attendance(sales_orders_frame(spark, sales(DANA, LUIS)), scanned)

    holders = {r.acct_id: r.account_holder_name for r in scanned.union(unscanned).collect()}
    assert holders == {
        "3f2b9c1e-7a4d-4e8b-9c2f-1a2b3c4d5e6f": "Dana Whitfield",
        "8c1d2e3f-4a5b-4c6d-8e7f-90a1b2c3d4e5": "Luis Ortega",
    }


def test_partner_linked_account_without_email_keeps_holder_name(spark):
    """account.updated v2 made email nullable; the holder name must not depend on it."""
    row = scanned_rows(spark, PARTNER_LINKED).collect()[0]

    assert row.account_holder_name == "Luis Ortega"
