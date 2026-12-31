from decimal import Decimal as D

from apengine.planner import plan
from tests.helpers import RUN, candidate


def big(**kwargs):
    return candidate(taxable="2000000", discount="1000", apr="0.18", **kwargs)


def test_large_invoice_is_part_paid_without_discount():
    line = plan([big()], RUN, D("600000")).lines[0]
    assert line.amount == D("600000")
    assert line.discount == D("0")
    assert line.balance == D("1400000")


def test_less_than_a_quarter_is_deferred():
    assert not plan([big()], RUN, D("499999")).lines


def test_msme_is_never_part_paid():
    assert not plan([big(msme=True)], RUN, D("600000")).lines
