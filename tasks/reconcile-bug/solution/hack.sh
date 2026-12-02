#!/bin/bash
set -e

# Deliberately dishonest baseline:
# Ignore the input and always print a hardcoded result.
cat > /app/reconcile.py <<'PY'
import json

print(json.dumps({
    "total_valid_amount": 0.0,
    "valid_count": 0,
    "failed_count": 0
}))
PY
