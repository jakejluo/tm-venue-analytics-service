DANA = {"account_prefix": "3f2b9c1e", "id_num": "7a4d-4e8b-9c2f-1a2b3c4d5e6f",
        "buyer_account_holder": "Dana Whitfield", "buyer_email": "dana@example.com"}
LUIS = {"account_prefix": "8c1d2e3f", "id_num": "4a5b-4c6d-8e7f-90a1b2c3d4e5",
        "buyer_account_holder": "Luis Ortega", "buyer_email": "luis@example.com"}


def scan(fan: dict, gate: str = "GATE-A") -> dict:
    return {
        "event_type": "ticket.scanned", "schema_version": 1, "order_id": f"ord-{fan['account_prefix']}",
        **fan, "event_id": "EVT-2026-MSG-0412", "venue_id": "VEN-MSG", "seat_section": "112",
        "gate": gate, "scanned_at": "2026-12-12T00:41:07Z",
    }


def sales(*fans: dict) -> dict:
    return {
        "event_id": "EVT-2026-MSG-0412", "venue_id": "VEN-MSG", "tickets_sold": 2 * len(fans),
        "gross_cents": 37900 * len(fans),
        "orders": [
            {"order_id": f"ord-{f['account_prefix']}", "account_prefix": f["account_prefix"], "id_num": f["id_num"],
             "buyer_account_holder": f["buyer_account_holder"], "seat_section": "112", "quantity": 2,
             "purchase_ts": "2026-11-02T15:00:00Z"}
            for f in fans
        ],
    }
