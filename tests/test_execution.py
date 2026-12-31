from decimal import Decimal as D

from apengine.execution import execute, update_ledger
from apengine.planner import plan
from tests.helpers import RUN, candidate


def proposal():
    return plan([candidate("A"), candidate("B", vendor="V2")], RUN, D("5000"))


def test_late_invoice_hold_removes_it():
    run = execute(proposal(), held_invoices={"A"})
    assert [x.invoice_id for x in run.paid] == ["B"]
    assert run.removed[0].reason == "invoice hold"


def test_late_vendor_hold_removes_it():
    run = execute(proposal(), held_vendors={"V2"})
    assert [x.invoice_id for x in run.paid] == ["A"]


def test_ledger_changes_only_for_paid_invoices():
    run = execute(proposal(), held_invoices={"A"})
    ledger = update_ledger({"A": D("1000"), "B": D("1000")}, run)
    assert ledger == {"A": D("1000"), "B": D("0")}
