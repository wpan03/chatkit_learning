from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .models import CustomerRecord

DATA_PATH = Path(__file__).resolve().parent / "data" / "customers.json"


@lru_cache(maxsize=1)
def load_customer_records() -> tuple[CustomerRecord, ...]:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    return tuple(CustomerRecord.model_validate(item) for item in raw)
