import json
from urllib.request import urlopen

from etl.config import TICKETING_SERVICE_URL


def fetch_event_sales(event_id: str, base_url: str = TICKETING_SERVICE_URL) -> dict:
    """GET /v1/events/{event_id}/sales on tm-ticketing-service."""
    with urlopen(f"{base_url}/v1/events/{event_id}/sales", timeout=5) as response:
        return json.load(response)
