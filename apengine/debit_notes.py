"""Debit note allocation and carry-forward (BR-05, BR-06)."""
from .models import ZERO


def allocate(notes, invoices, capacity):
    """Share debit notes across one run's eligible (not held) invoices.

    capacity: invoice_id -> most that can be deducted from that invoice
              (gross - TDS - discount).
    Returns (applied, carried): applied is invoice_id -> amount,
    carried is note_id -> unused balance for later runs.
    Nothing is modified; execution consumes the notes only when paid.
    """
    room = dict(capacity)
    applied = {inv.invoice_id: ZERO for inv in invoices}
    carried = {}
    oldest_first = sorted(invoices, key=lambda i: (i.invoice_date, i.invoice_id))
    known = {inv.invoice_id: inv for inv in invoices}

    # Linked notes first, so unlinked ones cannot take their invoice's room.
    for note in sorted(notes, key=lambda n: (n.invoice_id is None, n.note_id)):
        left = note.amount
        same_vendor = [i for i in oldest_first if i.vendor_id == note.vendor_id]
        if note.invoice_id is None:
            targets = same_vendor                            # BR-05
        elif note.invoice_id in known:
            linked = known[note.invoice_id]
            targets = [linked] + [i for i in same_vendor if i != linked]
        else:
            targets = []        # linked invoice is held or closed: wait

        for inv in targets:                                  # BR-06
            used = min(left, room[inv.invoice_id])
            applied[inv.invoice_id] += used
            room[inv.invoice_id] -= used
            left -= used
        if left > 0:
            carried[note.note_id] = left
    return applied, carried
