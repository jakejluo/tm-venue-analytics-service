"""Every minute: venue capacity % per live event, plus SOLD_NOT_SCANNED attendance rows."""
import sys
from datetime import datetime, timezone

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from etl.alerts import CAPACITY_ALERT_THRESHOLD_PCT, capacity_alert_message
from etl.clients.ticketing_client import fetch_event_sales
from etl.config import (
    FAN_ATTENDANCE_FACT,
    VENUE_CAPACITY_SNAPSHOTS,
    VENUE_DIM,
    WAREHOUSE_JDBC_URL,
    WAREHOUSE_PROPERTIES,
)
from etl.contract import ACCOUNT_HOLDER_NAME, ACCOUNT_HOLDER_SOURCE
from etl.schemas import SALES_ORDER_SCHEMA


def sales_orders_frame(spark: SparkSession, sales: dict) -> DataFrame:
    return (
        spark.createDataFrame(sales["orders"], SALES_ORDER_SCHEMA)
        .withColumn("event_id", F.lit(sales["event_id"]))
        .withColumn("venue_id", F.lit(sales["venue_id"]))
    )


def to_unscanned_attendance(orders: DataFrame, attendance: DataFrame) -> DataFrame:
    scanned = attendance.select("acct_id", "event_id").distinct()
    return (
        orders.withColumn("acct_id", F.concat_ws("-", "account_prefix", "id_num"))
        .join(scanned, ["acct_id", "event_id"], "left_anti")
        .select(
            "acct_id",
            F.col(ACCOUNT_HOLDER_SOURCE).alias(ACCOUNT_HOLDER_NAME),
            "event_id",
            "venue_id",
            "seat_section",
            F.lit(None).cast("string").alias("gate"),
            F.lit(None).cast("timestamp").alias("scanned_at"),
            F.lit("SOLD_NOT_SCANNED").alias("attendance_status"),
        )
    )


def to_capacity_snapshot(attendance: DataFrame, venues: DataFrame, sales: dict, snapshot_ts: datetime) -> DataFrame:
    scanned = (
        attendance.filter(F.col("event_id") == sales["event_id"])
        .filter(F.col("attendance_status") == "SCANNED")
        .groupBy("event_id", "venue_id")
        .agg(F.count("*").alias("tickets_scanned"))
    )
    capacity_pct = F.round(F.col("tickets_scanned") / F.col("venue_capacity") * 100, 2)
    return (
        scanned.join(venues.select("venue_id", "venue_capacity"), "venue_id")
        .withColumn("tickets_sold", F.lit(sales["tickets_sold"]))
        .withColumn("capacity_pct", capacity_pct)
        .withColumn("alert_triggered", F.col("capacity_pct") >= CAPACITY_ALERT_THRESHOLD_PCT)
        .withColumn("snapshot_ts", F.lit(snapshot_ts))
        .select(
            "snapshot_ts", "event_id", "venue_id", "venue_capacity",
            "tickets_sold", "tickets_scanned", "capacity_pct", "alert_triggered",
        )
    )


def main(event_ids: list[str]) -> None:
    spark = SparkSession.builder.appName("capacity-snapshot-job").getOrCreate()
    read = lambda table: spark.read.jdbc(WAREHOUSE_JDBC_URL, table, properties=WAREHOUSE_PROPERTIES)
    attendance, venues = read(FAN_ATTENDANCE_FACT), read(VENUE_DIM)
    now = datetime.now(timezone.utc)

    for event_id in event_ids:
        sales = fetch_event_sales(event_id)
        snapshot = to_capacity_snapshot(attendance, venues, sales, now)
        snapshot.write.jdbc(WAREHOUSE_JDBC_URL, VENUE_CAPACITY_SNAPSHOTS, mode="append", properties=WAREHOUSE_PROPERTIES)
        for row in snapshot.collect():
            if message := capacity_alert_message(row.venue_id, row.event_id, row.capacity_pct):
                print(message)

        unscanned = to_unscanned_attendance(sales_orders_frame(spark, sales), attendance)
        unscanned.write.jdbc(WAREHOUSE_JDBC_URL, FAN_ATTENDANCE_FACT, mode="append", properties=WAREHOUSE_PROPERTIES)


if __name__ == "__main__":
    main(sys.argv[1:])
