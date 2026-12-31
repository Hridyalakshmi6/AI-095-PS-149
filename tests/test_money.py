from datetime import date, timedelta
from decimal import Decimal as D

import pytest

from apengine.debit_notes import allocate
from apengine.discount import best_discount
from apengine.models import DebitNote, Invoice, Vendor
from apengine.tax import net_payable, tds

RUN = date(2026, 1, 1)


def invoice(iid="I1", day=RUN, taxable="100000", gst="18000"):
    return Invoice(iid, "V1", day, D(taxable), D(gst), D("0.02"))


def disc(days_early, cof="0.09", vendor=Vendor("V1", dynamic_opt_in=True)):
    return best_discount(invoice(), vendor, RUN,
                         RUN + timedelta(days=days_early), D(cof))


def test_tds_excludes_gst():
    assert tds(invoice()) == D("2000.00")


def test_worked_example():
    vendor = Vendor("V1", static_rate=D("0.02"), static_days=10)
    d = disc(30, vendor=vendor)
    assert d.amount == D("2000.00")
    assert net_payable(invoice(), discount=d.amount) == D("114000.00")


@pytest.mark.parametrize("days, amount", [
    (5, "0.00"),        # 0.247% is below the floor
    (6, "295.89"),
    (61, "3000.00"),    # capped at 3%
    (0, "0.00"),
])
def test_dynamic_limits(days, amount):
    assert disc(days).amount == D(amount)


def test_cost_of_funds_equal_to_apr_is_not_taken():
    assert disc(30, cof="0.18").kind == "NONE"


def test_static_window_closed():
    vendor = Vendor("V1", static_rate=D("0.02"), static_days=10)
    late = best_discount(invoice(day=RUN - timedelta(days=11)), vendor, RUN,
                         RUN + timedelta(days=19), D("0.09"))
    assert late.kind == "NONE"


def test_debit_note_goes_to_oldest_and_carries_forward():
    old = invoice("I1", RUN - timedelta(days=5))
    new = invoice("I2")
    room = {"I1": D("1000"), "I2": D("500")}
    applied, carried = allocate([DebitNote("N1", "V1", D("1800"))], [new, old], room)
    assert applied == {"I1": D("1000"), "I2": D("500")}
    assert carried == {"N1": D("300")}


def test_note_linked_to_held_invoice_waits():
    note = DebitNote("N1", "V1", D("100"), invoice_id="HELD")
    applied, carried = allocate([note], [invoice()], {"I1": D("1000")})
    assert applied == {"I1": D("0")}
    assert carried == {"N1": D("100")}
