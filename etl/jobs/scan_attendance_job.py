"""Streams ticket.scanned into analytics.fan_attendance_fact."""
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from etl.config import FAN_ATTENDANCE_FACT, KAFKA_BROKERS, WAREHOUSE_JDBC_URL, WAREHOUSE_PROPERTIES
from etl.contract import ACCOUNT_HOLDER_NAME, ACCOUNT_HOLDER_SOURCE
from etl.schemas import TICKET_SCANNED_SCHEMA

TICKET_SCANNED_TOPIC = "ticket.scanned"


def to_attendance_fact(scans: DataFrame) -> DataFrame:
    return scans.select(
        F.concat_ws("-", "account_prefix", "id_num").alias("acct_id"),
        F.col(ACCOUNT_HOLDER_SOURCE).alias(ACCOUNT_HOLDER_NAME),
        "event_id",
        "venue_id",
        "seat_section",
        "gate",
        F.to_timestamp("scanned_at").alias("scanned_at"),
        F.lit("SCANNED").alias("attendance_status"),
    )


def _write_batch(batch: DataFrame, _batch_id: int) -> None:
    batch.write.jdbc(WAREHOUSE_JDBC_URL, FAN_ATTENDANCE_FACT, mode="append", properties=WAREHOUSE_PROPERTIES)


def main() -> None:
    spark = SparkSession.builder.appName("scan-attendance-job").getOrCreate()
    scans = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BROKERS)
        .option("subscribe", TICKET_SCANNED_TOPIC)
        .load()
        .select(F.from_json(F.col("value").cast("string"), TICKET_SCANNED_SCHEMA).alias("e"))
        .select("e.*")
    )
    to_attendance_fact(scans).writeStream.foreachBatch(_write_batch).start().awaitTermination()


if __name__ == "__main__":
    main()
