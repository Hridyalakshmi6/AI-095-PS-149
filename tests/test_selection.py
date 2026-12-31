from apengine.planner import select
from tests.helpers import RUN, candidate


def test_due_in_seven_days_is_included():
    assert select([candidate(due=7)], RUN)


def test_due_in_eight_days_is_left_out():
    assert not select([candidate(due=8)], RUN)


def test_discount_brings_a_later_invoice_in():
    assert select([candidate(due=30, discount="20", apr="0.18")], RUN)
