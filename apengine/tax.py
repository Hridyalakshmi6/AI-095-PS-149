"""TDS (BR-07) and net payable (BR-13)."""
from decimal import Decimal

from .models import Invoice, ZERO, money


def tds(invoice: Invoice) -> Decimal:
    """BR-07: TDS is charged on the taxable value only, never on GST."""
    return money(invoice.taxable * invoice.tds_rate)


def net_payable(invoice: Invoice, debit: Decimal = ZERO,
                discount: Decimal = ZERO) -> Decimal:
    """BR-13: invoice amount - TDS - debit notes - discount."""
    return invoice.gross - tds(invoice) - debit - discount
