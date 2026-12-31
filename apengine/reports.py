"""Text reports: proposal, executed run, MSME interest and ageing."""
from .models import ZERO

BUCKETS = ("NOT DUE", "1-30", "31-60", "61-90", "90+")


def proposal_report(proposal):
    out = [f"PROPOSAL {proposal.run_date} CAP {proposal.cap:.2f}",
           "invoice,discount,tds,debit_note,net,priority"]
    for x in proposal.lines:
        out.append(f"{x.invoice_id},{x.discount:.2f},{x.tds:.2f},"
                   f"{x.debit:.2f},{x.amount:.2f},{x.priority}")
    out += [f"DEFERRED {d.invoice_id}: {d.reason}" for d in proposal.deferred]
    return "\n".join(out)


def executed_report(run):
    out = [f"EXECUTED RUN {run.run_date}", "vendor,invoices,net,mode"]
    for i in run.instructions:
        out.append(f"{i.vendor_id},{' '.join(i.invoice_ids)},"
                   f"{i.amount:.2f},{i.mode}")
    out += [f"REMOVED {d.invoice_id}: {d.reason}" for d in run.removed]
    out += [f"DEFERRED {d.invoice_id}: {d.reason}" for d in run.deferred]
    return "\n".join(out)


def interest_report(interest):
    """interest: invoice_id -> MSME interest (calculated in interest.py)."""
    out = ["MSME INTEREST", "invoice,interest"]
    out += [f"{iid},{interest[iid]:.2f}" for iid in sorted(interest)]
    return "\n".join(out)


def bucket(due_date, as_of):
    days = (as_of - due_date).days
    if days <= 0:
        return BUCKETS[0]
    return BUCKETS[min((days - 1) // 30 + 1, 4)]


def ageing_report(items, as_of):
    """items: (vendor_id, due_date, amount_owed) for every open invoice."""
    table = {}
    for vendor_id, due_date, amount in items:
        row = table.setdefault(vendor_id, dict.fromkeys(BUCKETS, ZERO))
        row[bucket(due_date, as_of)] += amount

    out = [f"AGEING {as_of}", "vendor," + ",".join(BUCKETS)]
    for vendor_id in sorted(table):
        values = ",".join(f"{table[vendor_id][b]:.2f}" for b in BUCKETS)
        out.append(f"{vendor_id},{values}")
    return "\n".join(out)
