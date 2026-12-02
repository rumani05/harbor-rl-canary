# Transaction Reconciliation

You are given a Python command-line application at
/app/reconcile.py that processes transaction records from a CSV file.

Your task is to inspect, debug, and repair the application so
that it follows the business requirements below.

## Input Format

The input CSV contains these columns:

- tx_id: Transaction identifier
- timestamp: Transaction timestamp in ISO 8601 format
- amount: Transaction amount
- status: Transaction status

## Business Requirements

1. The application must accept a CSV file path as a
   command-line argument.

2. Each transaction must have a non-empty transaction ID,
   a valid ISO 8601 timestamp, a valid positive amount,
   and a status.

3. Malformed records and records with invalid or non-positive
   amounts must be ignored without terminating the entire run.

4. Transaction IDs must be unique in the final reconciliation.
   If multiple records have the same transaction ID, retain
   the record with the latest actual timestamp.

5. Timestamps must be compared chronologically, taking
   timezone offsets into account. Timestamps without an
   explicit timezone should be interpreted as UTC.

6. If duplicate records have exactly the same timestamp,
   the record appearing later in the CSV file takes precedence.

7. After deduplication:
   - SUCCESS records contribute to total_valid_amount
     and valid_count.
   - FAILED records contribute to failed_count.
   - Other statuses are excluded from both counts and totals.

8. Status values should be compared without being affected
   by surrounding whitespace or letter case.

## Output Requirements

The program must print a valid JSON object containing:

- total_valid_amount
- valid_count
- failed_count

The total must represent the sum of amounts belonging to
valid transactions.

## Error Handling

The application must handle missing or unreadable input files
gracefully. It must not expose an unhandled Python traceback
for expected input errors.

## Constraints

- Keep the application implemented in Python.
- Do not remove the command-line interface.
- Do not hardcode results for particular input files.
- The solution must work for unseen valid and malformed
  transaction datasets.
