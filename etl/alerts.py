CAPACITY_ALERT_THRESHOLD_PCT = 90.0


def capacity_alert_message(venue_id: str, event_id: str, capacity_pct: float) -> str | None:
    if capacity_pct < CAPACITY_ALERT_THRESHOLD_PCT:
        return None
    return f"[capacity] {venue_id} / {event_id} at {capacity_pct:.1f}% (threshold {CAPACITY_ALERT_THRESHOLD_PCT:.0f}%)"
