from collections import namedtuple
from decimal import Decimal as D

from apengine.batching import batch

Line = namedtuple("Line", "vendor_id invoice_id amount")


def test_one_instruction_per_vendor():
    result = batch([Line("V1", "I1", D("100")), Line("V1", "I2", D("50"))])
    assert len(result) == 1
    assert result[0].amount == D("150")
    assert result[0].invoice_ids == ("I1", "I2")


def test_exactly_two_lakh_goes_by_rtgs():
    result = batch([Line("V1", "I1", D("150000")), Line("V1", "I2", D("50000"))])
    assert result[0].mode == "RTGS"


def test_below_two_lakh_goes_by_neft():
    assert batch([Line("V1", "I1", D("199999.99"))])[0].mode == "NEFT"


def test_nothing_to_pay_gives_no_instruction():
    assert batch([Line("V1", "I1", D("0.00"))]) == []
