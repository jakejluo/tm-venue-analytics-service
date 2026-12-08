import os

KAFKA_BROKERS = os.getenv("KAFKA_BROKERS", "localhost:9092")
TICKETING_SERVICE_URL = os.getenv("TICKETING_SERVICE_URL", "http://ticketing-service:8080")
WAREHOUSE_JDBC_URL = os.getenv("WAREHOUSE_JDBC_URL", "jdbc:postgresql://warehouse:5432/analytics")
WAREHOUSE_PROPERTIES = {
    "user": os.getenv("WAREHOUSE_USER", "etl"),
    "password": os.getenv("WAREHOUSE_PASSWORD", ""),
    "driver": "org.postgresql.Driver",
}

FAN_ATTENDANCE_FACT = "analytics.fan_attendance_fact"
VENUE_CAPACITY_SNAPSHOTS = "analytics.venue_capacity_snapshots"
VENUE_DIM = "analytics.venue_dim"
