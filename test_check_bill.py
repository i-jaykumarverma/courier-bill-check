import unittest
from pathlib import Path

from check_bill import check, read_csv

DATA = Path(__file__).parent / "sample_data"
ORDER = {"awb": "X1", "order_id": "O1", "zone": "A", "weight_kg": "0.4",
         "length_cm": "10", "breadth_cm": "10", "height_cm": "10"}
RATES = [{"zone": "A", "first_slab": "30", "extra_slab": "20"}]


def line(**kw):
    return {"awb": "X1", "zone": "A", "charged_weight_kg": "0.5", "amount": "30", **kw}


class CheckBill(unittest.TestCase):
    def test_correct_line_is_not_listed(self):
        self.assertEqual(check([ORDER], [line()], RATES), [])

    def test_volumetric_weight_is_used(self):
        big = {**ORDER, "length_cm": "30", "breadth_cm": "20", "height_cm": "10"}  # 1.2 kg
        self.assertEqual(check([big], [line(charged_weight_kg="1.5", amount="70")], RATES), [])

    def test_duplicate_and_unknown(self):
        rows = check([ORDER], [line(), line(), line(awb="X9")], RATES)
        self.assertEqual([r["issues"] for r in rows], ["billed twice", "not in our orders"])
        self.assertEqual([r["excess"] for r in rows], ["30.00", "30.00"])

    def test_wrong_rate(self):
        self.assertEqual(check([ORDER], [line(amount="45")], RATES)[0]["excess"], "15.00")

    def test_sample_data(self):
        rows = check(*(read_csv(DATA / f"{n}.csv") for n in ("orders", "courier_bill", "rate_card")))
        self.assertEqual([r["awb"] for r in rows],
                         ["SMP1002", "SMP1003", "SMP1005", "SMP1006", "SMP1999"])


if __name__ == "__main__":
    unittest.main()
