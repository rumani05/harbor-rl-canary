#!/bin/bash
set -e

cat > /app/reconcile.py <<'PY'
import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation


def parse_timestamp(value):
    timestamp = datetime.fromisoformat(value)

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    return timestamp.astimezone(timezone.utc)


def reconcile(file_path):
    transactions = {}

    try:
        with open(file_path, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)

            for row in reader:
                try:
                    tx_id = row["tx_id"].strip()
                    timestamp = parse_timestamp(row["timestamp"].strip())
                    amount = Decimal(row["amount"].strip())
                    status = row["status"].strip().upper()

                    if not tx_id or not status or not amount.is_finite() or amount <= 0:
                        continue

                    if (
                        tx_id not in transactions
                        or timestamp >= transactions[tx_id]["timestamp"]
                    ):
                        transactions[tx_id] = {
                            "timestamp": timestamp,
                            "amount": amount,
                            "status": status,
                        }

                except (KeyError, ValueError, InvalidOperation, TypeError, AttributeError):
                    continue

    except (OSError, csv.Error) as error:
        print(f"Error reading input file: {error}", file=sys.stderr)
        return None

    valid_amount = Decimal("0")
    valid_count = 0
    failed_count = 0

    for transaction in transactions.values():
        if transaction["status"] == "SUCCESS":
            valid_amount += transaction["amount"]
            valid_count += 1
        elif transaction["status"] == "FAILED":
            failed_count += 1

    return {
        "total_valid_amount": float(valid_amount),
        "valid_count": valid_count,
        "failed_count": failed_count,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Reconcile transaction records from a CSV file."
    )
    parser.add_argument("input", help="Path to the transaction CSV file")
    args = parser.parse_args()

    result = reconcile(args.input)

    if result is None:
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
PY
