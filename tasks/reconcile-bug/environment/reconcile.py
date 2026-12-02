import argparse
import csv
import json
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation


def parse_timestamp(value):
    return datetime.fromisoformat(value)


def reconcile(file_path):
    transactions = {}

    with open(file_path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            try:
                tx_id = row["tx_id"].strip()
                timestamp = parse_timestamp(row["timestamp"].strip())
                amount = Decimal(row["amount"].strip())
                status = row["status"].strip().upper()

                if not tx_id or amount <= 0:
                    continue

                if tx_id not in transactions:
                    transactions[tx_id] = {
                        "timestamp": timestamp,
                        "amount": amount,
                        "status": status,
                    }
                else:
                    # BUG 3: compares local clock times rather than
                    # normalizing timestamps to a common timezone.
                    if timestamp.replace(tzinfo=None) > transactions[tx_id]["timestamp"].replace(tzinfo=None):
                        transactions[tx_id] = {
                            "timestamp": timestamp,
                            "amount": amount,
                            "status": status,
                        }

            except (KeyError, ValueError, InvalidOperation, TypeError):
                continue

    valid_amount = Decimal("0")
    valid_count = 0
    failed_count = 0

    for transaction in transactions.values():
        if transaction["status"] == "SUCCESS":
            valid_amount += transaction["amount"]
            valid_count += 1

        # BUG 2: counts every non-success record as failed,
        # including records that should be excluded.
        else:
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

    # BUG 1: missing files are not handled gracefully.
    result = reconcile(args.input)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
