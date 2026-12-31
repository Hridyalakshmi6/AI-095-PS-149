from datetime import timedelta
from decimal import Decimal as D

from apengine.execution import execute
from apengine.planner import plan
from apengine.reports import (ageing_report, bucket, executed_report,
                              interest_report, proposal_report)
from tests.helpers import RUN, candidate


def test_proposal_and_run_reports():
    p = plan([candidate("A"), candidate("B")], RUN, D("1000"))
    assert "A,0.00,0.00,0.00,1000.00,5" in proposal_report(p)
    assert "DEFERRED B: cash cap" in proposal_report(p)
    assert "V1,A,1000.00,NEFT" in executed_report(execute(p))


def test_ageing_buckets():
    days = [0, 1, 30, 31, 90, 91]
    assert [bucket(RUN - timedelta(days=d), RUN) for d in days] == [
        "NOT DUE", "1-30", "1-30", "31-60", "61-90", "90+"]


def test_ageing_and_interest_reports():
    assert "V1,5.00,0.00" in ageing_report([("V1", RUN, D("5"))], RUN)
    assert "I1,12.50" in interest_report({"I1": D("12.5")})
