"""One payment instruction per vendor (BR-21, BR-22)."""
from dataclasses import dataclass
from decimal import Decimal

from .models import ZERO

RTGS_LIMIT = Decimal("200000")


@dataclass(frozen=True)
class Instruction:
    vendor_id: str
    invoice_ids: tuple
    amount: Decimal
    mode: str                  # RTGS or NEFT


def batch(lines):
    """lines: objects with vendor_id, invoice_id and amount."""
    by_vendor = {}
    for line in lines:
        by_vendor.setdefault(line.vendor_id, []).append(line)

    instructions = []
    for vendor_id in sorted(by_vendor):                          # BR-21
        group = by_vendor[vendor_id]
        total = sum((line.amount for line in group), ZERO)
        if total <= 0:          # fully covered by debit notes
            continue
        mode = "RTGS" if total >= RTGS_LIMIT else "NEFT"         # BR-22
        ids = tuple(line.invoice_id for line in group)
        instructions.append(Instruction(vendor_id, ids, total, mode))
    return instructions
