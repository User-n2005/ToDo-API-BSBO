
from datetime import date, datetime, timezone


def calculate_days_until_deadline(deadline_at: date | None):
    if deadline_at is None:
        return None

    today = datetime.now(timezone.utc).date()
    return (deadline_at - today).days


def calculate_urgency(deadline_at: date | None) -> bool:
    days = calculate_days_until_deadline(deadline_at)
    return days is not None and days <= 3


def determine_quadrant(is_important: bool, is_urgent: bool) -> str:
    if is_important:
        return "Q1" if is_urgent else "Q2"

    return "Q3" if is_urgent else "Q4"
