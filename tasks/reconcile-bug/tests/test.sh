#!/bin/bash

mkdir -p /logs/verifier

# Run all tests and generate the CTRF report.
# Do not stop when individual tests fail.
pytest --ctrf /logs/verifier/ctrf.json /tests/test_outputs.py -rA || true

# Calculate the weighted reward from the test report.
python3 /tests/score.py \
    /logs/verifier/ctrf.json \
    /logs/verifier/reward.txt
