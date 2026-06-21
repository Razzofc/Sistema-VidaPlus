from datetime import date, datetime
from typing import Any


def parse_date(val) -> date | None:
    if val is None:
        return None
    if isinstance(val, date):
        return val
    try:
        return date.fromisoformat(str(val))
    except Exception:
        return None


def parse_datetime(val) -> datetime | None:
    if val is None:
        return None
    if isinstance(val, datetime):
        return val
    try:
        return datetime.fromisoformat(str(val))
    except Exception:
        return None


def to_dict(obj: Any) -> dict | list:
    if obj is None:
        return {}
    if isinstance(obj, list):
        return [to_dict(i) for i in obj]
    if not hasattr(obj, "__table__"):
        return obj
    result = {}
    for col in obj.__table__.columns:
        val = getattr(obj, col.name)
        if hasattr(val, "isoformat"):
            val = val.isoformat()
        result[col.name] = val
    return result


def paginated(total: int, page: int, items: list) -> dict:
    return {"total": total, "pagina": page, "dados": [to_dict(i) for i in items]}