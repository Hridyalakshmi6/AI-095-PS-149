"""Selection, priority, cash cap and partial payment (BR-14 to BR-18)."""
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from .discount import Discount
from .models import Invoice, ZERO, money
from .tax import net_payable, tds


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


def priority(candidate, run_date):
    """BR-16: 1 is paid first, 5 is paid last."""
    overdue = candidate.due_date < run_date
    if candidate.msme and overdue:
        return 1
    if candidate.critical:
        return 2
    if overdue:
        return 3
    if candidate.discount.amount > 0:
        return 4
    return 5


def rank(candidates, run_date):
    """Sort by priority; ties go to the due date, then invoice id (A-05)."""
    def key(c):
        level = priority(c, run_date)
        apr = c.discount.annual_return if level == 4 else 0
        return (level, -apr, c.due_date, c.invoice_id)
    return sorted(candidates, key=key)


@dataclass(frozen=True)
class Line:
    """One invoice to be paid."""
    invoice_id: str
    vendor_id: str
    amount: Decimal
    tds: Decimal
    debit: Decimal
    discount: Decimal
    priority: int
    balance: Decimal = ZERO                 # still owed after this payment


@dataclass(frozen=True)
class Deferred:
    invoice_id: str
    reason: str


@dataclass(frozen=True)
class Proposal:
    run_date: date
    cap: Decimal
    lines: tuple
    deferred: tuple


PARTIAL_LIMIT = Decimal("1000000")          # 10 lakh
MIN_PART = Decimal("0.25")


def can_part_pay(candidate, remaining):
    """BR-17, BR-18. Both limits use the gross amount (A-06)."""
    gross = candidate.invoice.gross
    return (not candidate.msme
            and gross > PARTIAL_LIMIT
            and remaining >= money(gross * MIN_PART))


def plan(candidates, run_date, cap):
    """BR-15: pay in priority order without going over the cap.

    A smaller invoice further down may use the cap that is left (A-05).
    """
    remaining = cap
    lines, deferred = [], []
    for c in rank(select(candidates, run_date), run_date):
        tax = tds(c.invoice)
        amount = net_payable(c.invoice, c.debit, c.discount.amount)
        level = priority(c, run_date)
        if amount <= remaining:
            lines.append(Line(c.invoice_id, c.vendor_id, amount, tax,
                              c.debit, c.discount.amount, level))
            remaining -= amount
        elif can_part_pay(c, remaining):
            # BR-18: no discount. TDS and debit notes come off in full now.
            owed = net_payable(c.invoice, c.debit)
            lines.append(Line(c.invoice_id, c.vendor_id, remaining, tax,
                              c.debit, ZERO, level, owed - remaining))
            remaining = ZERO
        else:
            deferred.append(Deferred(c.invoice_id, "cash cap"))
    return Proposal(run_date, cap, tuple(lines), tuple(deferred))
