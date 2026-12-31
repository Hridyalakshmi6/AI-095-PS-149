from decimal import Decimal as D

from apengine.planner import plan
from tests.helpers import RUN, candidate


def test_cap_reached_exactly_pays_in_full():
    p = plan([candidate("A"), candidate("B")], RUN, D("2000"))
    assert [x.invoice_id for x in p.lines] == ["A", "B"]


def test_smaller_invoice_uses_leftover_cap():
    items = [candidate("A", taxable="800"), candidate("B", taxable="500"),
             candidate("C", taxable="200")]
    p = plan(items, RUN, D("1000"))
    assert [x.invoice_id for x in p.lines] == ["A", "C"]
    assert p.deferred[0].invoice_id == "B"
