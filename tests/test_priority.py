from apengine.planner import rank
from tests.helpers import RUN, candidate


def test_priority_order():
    items = [
        candidate("NOTDUE", due=3),
        candidate("LOWAPR", due=20, discount="10", apr="0.18"),
        candidate("HIGHAPR", due=20, discount="10", apr="0.36"),
        candidate("OLD", due=-2),
        candidate("OLDER", due=-9),
        candidate("CRITICAL", due=5, critical=True),
        candidate("MSME", due=-1, msme=True),
    ]
    assert [c.invoice_id for c in rank(items, RUN)] == [
        "MSME", "CRITICAL", "OLDER", "OLD", "HIGHAPR", "LOWAPR", "NOTDUE"]


def test_tie_goes_to_invoice_id():
    items = [candidate("B"), candidate("A")]
    assert [c.invoice_id for c in rank(items, RUN)] == ["A", "B"]
