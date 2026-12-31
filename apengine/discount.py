"""Early-payment discounts (BR-08 to BR-12)."""
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from .models import Invoice, Vendor, ZERO, money

DEFAULT_APR = Decimal("0.18")
MIN_RATE = Decimal("0.0025")
MAX_RATE = Decimal("0.03")


@dataclass(frozen=True)
class Discount:
    amount: Decimal = ZERO
    kind: str = "NONE"                    # STATIC, DYNAMIC or NONE
    annual_return: Decimal = Decimal("0")  # used for priority (BR-16)


def _static(invoice, vendor, run_date, days_early):
    """BR-08: flat rate if paid within the window from invoice date."""
    last_day = invoice.invoice_date + timedelta(days=vendor.static_days)
    if vendor.static_rate <= 0 or run_date > last_day:
        return None
    annual = vendor.static_rate * 365 / days_early          # A-03
    return Discount(money(invoice.taxable * vendor.static_rate), "STATIC", annual)


def _dynamic(invoice, vendor, days_early, apr):
    """BR-09, BR-10: sliding scale with a 0.25% floor and a 3% cap."""
    if not vendor.dynamic_opt_in:
        return None
    rate = apr * days_early / 365
    if rate < MIN_RATE:
        return None
    rate = min(rate, MAX_RATE)
    return Discount(money(invoice.taxable * rate), "DYNAMIC", apr)


def best_discount(invoice: Invoice, vendor: Vendor, run_date: date,
                  due_date: date, cost_of_funds: Decimal,
                  apr: Decimal = DEFAULT_APR) -> Discount:
    """BR-11, BR-12: the largest profitable discount, on taxable value only."""
    days_early = (due_date - run_date).days                  # A-02
    if days_early <= 0:
        return Discount()
    options = [_static(invoice, vendor, run_date, days_early),
               _dynamic(invoice, vendor, days_early, apr)]
    profitable = [d for d in options if d and d.annual_return > cost_of_funds]
    return max(profitable, key=lambda d: d.amount, default=Discount())
