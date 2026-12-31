"""Shared data models. Agree any change with the whole team."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

ZERO = Decimal("0.00")


def money(value: Decimal) -> Decimal:
    """Round to the paisa, half up (assumption A-08)."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Vendor:
    vendor_id: str
    dynamic_opt_in: bool = False
    static_rate: Decimal = Decimal("0")   # 2/10 net 30 -> 0.02
    static_days: int = 0                  # 2/10 net 30 -> 10


@dataclass(frozen=True)
class Invoice:
    invoice_id: str
    vendor_id: str
    invoice_date: date
    taxable: Decimal
    gst: Decimal
    tds_rate: Decimal                     # 2% -> 0.02

    @property
    def gross(self) -> Decimal:
        return self.taxable + self.gst


@dataclass(frozen=True)
class DebitNote:
    note_id: str
    vendor_id: str
    amount: Decimal
    invoice_id: Optional[str] = None      # None means unlinked
