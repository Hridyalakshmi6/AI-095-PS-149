"""Execute a proposal and update balances (BR-02)."""
from dataclasses import dataclass
from datetime import date

from .batching import batch
from .planner import Deferred, Proposal


@dataclass(frozen=True)
class ExecutedRun:
    run_date: date
    paid: tuple
    removed: tuple
    deferred: tuple
    instructions: tuple


def execute(proposal: Proposal, held_invoices=(), held_vendors=()):
    """Drop anything held since the proposal. Freed cap is not reused (A-09)."""
    paid, removed = [], []
    for line in proposal.lines:
        if line.vendor_id in held_vendors:
            removed.append(Deferred(line.invoice_id, "vendor hold"))
        elif line.invoice_id in held_invoices:
            removed.append(Deferred(line.invoice_id, "invoice hold"))
        else:
            paid.append(line)
    return ExecutedRun(proposal.run_date, tuple(paid), tuple(removed),
                       proposal.deferred, tuple(batch(paid)))


def update_ledger(ledger, run):
    """ledger: invoice_id -> amount still owed. Returns an updated copy."""
    updated = dict(ledger)
    for line in run.paid:
        updated[line.invoice_id] = line.balance
    return updated
