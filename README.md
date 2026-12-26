# Courier bill check

![tests](https://github.com/i-jaykumarverma/courier-bill-check/actions/workflows/tests.yml/badge.svg)

A small Python tool that checks a courier bill against order data and lists only the lines that need attention.

It finds:

- parcels billed twice
- parcels that are not in the order data
- wrong zone
- wrong weight (it compares actual and volumetric weight, rounded up to the next 0.5 kg)
- wrong rate

All files in `sample_data` are made up. They do not come from any real business or courier.

## Run it

Python 3.9 or newer. No extra packages are needed.

```
python check_bill.py
```

Output on the sample data:

```
8 bill lines checked, 5 need attention

SMP1002  billed  100.00  expected   80.00  weight 2.0 kg, expected 1.5 kg
SMP1003  billed  130.00  expected   80.00  zone D, expected C
SMP1005  billed   30.00  expected    0.00  billed twice
SMP1006  billed   95.00  expected   80.00  rate does not match
SMP1999  billed   40.00  expected    0.00  not in our orders

Possible excess: 155.00
Saved to differences.csv
```

## Use your own data

Put `orders.csv`, `courier_bill.csv` and `rate_card.csv` in one folder, with the same column names as the sample files, then run:

```
python check_bill.py --data my_folder --out differences.csv
```

The weight slab, volumetric divisor and rounding tolerance are set at the top of `check_bill.py`. Check them against your courier contract, because they differ between couriers.

## Tests

```
python -m unittest
```

## Limits

The tool covers forward charges only. COD fees, return charges, fuel surcharge and tax are not included. A person should review the list before raising a dispute.
