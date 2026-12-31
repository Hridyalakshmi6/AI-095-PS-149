from datetime import date, timedelta
from decimal import Decimal as D

from apengine.discount import Discount
from apengine.models import Invoice
from apengine.planner import Candidate

RUN = date(2027, 1, 4)


def candidate(iid="I1", due=0, taxable="1000", discount="0", apr="0",
              vendor="V1", **flags):
    """due: days from the run date (negative means overdue)."""
    invoice = Invoice(iid, vendor, RUN - timedelta(days=30), D(taxable),
                      D("0"), D("0"))
    disc = Discount(D(discount), "DYNAMIC" if D(discount) else "NONE", D(apr))
    return Candidate(invoice, RUN + timedelta(days=due), discount=disc, **flags)
