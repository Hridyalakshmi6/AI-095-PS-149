from datetime import date
from decimal import Decimal as D

from apengine.discount import best_discount
from apengine.models import Invoice, Vendor
from apengine.tax import net_payable, tds

vendor = Vendor("V1", static_rate=D("0.02"), static_days=10)
bill = Invoice("I1", "V1", date(2027, 1, 1), D("100000"), D("18000"), D("0.02"))

# run date, due date, cost of funds
disc = best_discount(bill, vendor, date(2027, 1, 1), date(2027, 1, 31), D("0.09"))

print("TDS:", tds(bill))
print("Discount:", disc.amount, disc.kind)
print("Net payable:", net_payable(bill, discount=disc.amount))