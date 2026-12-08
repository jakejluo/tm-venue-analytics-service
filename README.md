# tm-venue-analytics-service

Real-time venue capacity and fan attendance analytics.

| | |
|---|---|
| Stack | Python 3.12, PySpark 3.5 (Structured Streaming + batch), SQL warehouse models |
| Consumes | Kafka `ticket.scanned` (from `tm-ticketing-service`) |
| Calls | `tm-ticketing-service` `GET /v1/events/{event_id}/sales` |
| Writes | `analytics.fan_attendance_fact`, `analytics.venue_capacity_snapshots` |
| Alerts | venue capacity >= 90% of seated capacity |

| Job | Source | Target |
|---|---|---|
| `etl/jobs/scan_attendance_job.py` | `ticket.scanned` stream | `fan_attendance_fact` (`SCANNED` rows) |
| `etl/jobs/capacity_snapshot_job.py` | event sales API + `fan_attendance_fact` + `venue_dim` | `venue_capacity_snapshots`, `fan_attendance_fact` (`SOLD_NOT_SCANNED` rows) |

## Run

```bash
pip install -r requirements.txt     # needs Java 17+ for local Spark
pytest -q                           # local SparkSession, no Kafka / warehouse needed
```
