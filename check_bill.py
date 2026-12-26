"""Check a courier bill against order data and list only the lines that do not match.

Usage: python check_bill.py [--data sample_data] [--out differences.csv]
"""
import argparse
import csv
import math
from decimal import Decimal
from pathlib import Path

SLAB_KG = Decimal("0.5")
VOLUMETRIC_DIVISOR = Decimal("5000")
TOLERANCE = Decimal("1.00")  # ignore rounding differences up to this amount
FIELDS = ["awb", "order_id", "issues", "billed", "expected", "excess"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def chargeable_weight(order):
    """Higher of actual and volumetric weight, rounded up to the next slab."""
    size = Decimal(order["length_cm"]) * Decimal(order["breadth_cm"]) * Decimal(order["height_cm"])
    weight = max(Decimal(order["weight_kg"]), size / VOLUMETRIC_DIVISOR)
    return max(1, math.ceil(weight / SLAB_KG)) * SLAB_KG


def expected_amount(zone, weight, rates):
    rate = rates[zone]
    return Decimal(rate["first_slab"]) + (weight / SLAB_KG - 1) * Decimal(rate["extra_slab"])


def check(orders, bill, rate_card):
    orders = {o["awb"]: o for o in orders}
    rates = {r["zone"]: r for r in rate_card}
    seen, results = set(), []
    for line in bill:
        awb, billed = line["awb"], Decimal(line["amount"])
        order, issues, expected = orders.get(awb), [], Decimal(0)
        if awb in seen:
            issues.append("billed twice")
        elif order is None:
            issues.append("not in our orders")
        else:
            weight = chargeable_weight(order)
            expected = expected_amount(order["zone"], weight, rates)
            if line["zone"] != order["zone"]:
                issues.append(f"zone {line['zone']}, expected {order['zone']}")
            if Decimal(line["charged_weight_kg"]) != weight:
                issues.append(f"weight {line['charged_weight_kg']} kg, expected {weight} kg")
            if not issues and abs(billed - expected) > TOLERANCE:
                issues.append("rate does not match")
        seen.add(awb)
        if issues:
            results.append({"awb": awb, "order_id": order["order_id"] if order else "",
                            "issues": "; ".join(issues), "billed": f"{billed:.2f}",
                            "expected": f"{expected:.2f}", "excess": f"{billed - expected:.2f}"})
    return results


def main():
    p = argparse.ArgumentParser(description="Check a courier bill against order data.")
    p.add_argument("--data", default=str(Path(__file__).parent / "sample_data"))
    p.add_argument("--out", default="differences.csv")
    args = p.parse_args()
    data = Path(args.data)
    bill = read_csv(data / "courier_bill.csv")
    rows = check(read_csv(data / "orders.csv"), bill, read_csv(data / "rate_card.csv"))
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(bill)} bill lines checked, {len(rows)} need attention\n")
    for r in rows:
        print(f"{r['awb']}  billed {r['billed']:>7}  expected {r['expected']:>7}  {r['issues']}")
    print(f"\nPossible excess: {sum(Decimal(r['excess']) for r in rows):.2f}\nSaved to {args.out}")


if __name__ == "__main__":
    main()
