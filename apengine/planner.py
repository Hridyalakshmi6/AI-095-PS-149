"""Selection, priority, cash cap and partial payment (BR-14 to BR-18)."""
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from .discount import Discount
from .models import Invoice, ZERO


@dataclass(frozen=True)
class Candidate:
    """One open, unheld invoice with everything the planner needs."""
    invoice: Invoice
    due_date: date
    msme: bool = False
    critical: bool = False                  # statutory or critical vendor
    discount: Discount = Discount()
    debit: Decimal = ZERO

    @property
    def invoice_id(self):
        return self.invoice.invoice_id

    @property
    def vendor_id(self):
        return self.invoice.vendor_id


def select(candidates, run_date):
    """BR-14: due within 7 days, or has a profitable discount."""
    horizon = run_date + timedelta(days=7)
    return [c for c in candidates
            if c.due_date <= horizon or c.discount.amount > 0]
