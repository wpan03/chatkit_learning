from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class CustomerRecord(BaseModel):
    id: str
    name: str
    segment: Literal["SMB", "Mid-Market", "Enterprise"]
    arr_usd: float = Field(ge=0)
    industry: str
    last_active_date: date


class ScoredCustomerRecord(CustomerRecord):
    match_score: float = Field(ge=0)
