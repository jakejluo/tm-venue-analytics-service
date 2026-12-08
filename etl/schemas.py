from pyspark.sql.types import IntegerType, StringType, StructField, StructType

TICKET_SCANNED_SCHEMA = StructType(
    [
        StructField("event_type", StringType()),
        StructField("schema_version", IntegerType()),
        StructField("order_id", StringType()),
        StructField("account_prefix", StringType()),
        StructField("id_num", StringType()),
        StructField("buyer_account_holder", StringType()),
        StructField("buyer_email", StringType()),
        StructField("event_id", StringType()),
        StructField("venue_id", StringType()),
        StructField("seat_section", StringType()),
        StructField("gate", StringType()),
        StructField("scanned_at", StringType()),
    ]
)

SALES_ORDER_SCHEMA = StructType(
    [
        StructField("order_id", StringType()),
        StructField("account_prefix", StringType()),
        StructField("id_num", StringType()),
        StructField("buyer_account_holder", StringType()),
        StructField("seat_section", StringType()),
        StructField("quantity", IntegerType()),
        StructField("purchase_ts", StringType()),
    ]
)
