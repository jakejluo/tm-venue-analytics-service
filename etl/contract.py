"""Canonical field names shared by every job that writes analytics.fan_attendance_fact.

account_holder_name mirrors account-service.accounts.account_holder_name, which reaches this
service as ticket.scanned / sales `buyer_account_holder`. It is never an email address.
"""

ACCOUNT_HOLDER_NAME = "account_holder_name"
ACCOUNT_HOLDER_SOURCE = "buyer_account_holder"

FAN_ATTENDANCE_COLUMNS = (
    "acct_id",
    ACCOUNT_HOLDER_NAME,
    "event_id",
    "venue_id",
    "seat_section",
    "gate",
    "scanned_at",
    "attendance_status",
)
