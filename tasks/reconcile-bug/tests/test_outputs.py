import csv
import json
import subprocess
import tempfile
from pathlib import Path

import pytest


APP = Path("/app/reconcile.py")


def run_app(csv_content):
    """Create a temporary CSV and execute the submitted application."""
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".csv",
        newline="",
        encoding="utf-8",
        delete=False,
    ) as file:
        file.write(csv_content)
        csv_path = file.name

    try:
        return subprocess.run(
            ["python3", str(APP), csv_path],
            capture_output=True,
            text=True,
            timeout=10,
        )
    finally:
        Path(csv_path).unlink(missing_ok=True)


def get_result(csv_content):
    """Run the application and return its JSON output."""
    process = run_app(csv_content)

    assert process.returncode == 0, (
        f"Application failed: {process.stderr}"
    )

    try:
        return json.loads(process.stdout)
    except json.JSONDecodeError:
        pytest.fail("Application did not produce valid JSON")


def test_cli_and_status_filtering():
    """Weight: 0.20 - Correct CLI and status calculations."""
    data = """tx_id,timestamp,amount,status
TX1,2026-12-01T10:00:00+00:00,100,SUCCESS
TX2,2026-12-01T11:00:00+00:00,200,SUCCESS
TX3,2026-12-01T12:00:00+00:00,150,FAILED
TX4,2026-12-01T13:00:00+00:00,75,PENDING
"""

    result = get_result(data)

    assert result["total_valid_amount"] == pytest.approx(300.0)
    assert result["valid_count"] == 2
    assert result["failed_count"] == 1


def test_status_case_and_whitespace():
    """Weight: 0.10 - Status normalization."""
    data = """tx_id,timestamp,amount,status
TX1,2026-12-01T10:00:00+00:00,100, success
TX2,2026-12-01T11:00:00+00:00,50, FAILED
TX3,2026-12-01T12:00:00+00:00,25, pending
"""

    result = get_result(data)

    assert result["valid_count"] == 1
    assert result["failed_count"] == 1
    assert result["total_valid_amount"] == pytest.approx(100.0)


def test_invalid_records_are_ignored():
    """Weight: 0.15 - Malformed and invalid records."""
    data = """tx_id,timestamp,amount,status
TX1,2026-12-01T10:00:00+00:00,100,SUCCESS
TX2,2026-12-01T10:00:00+00:00,-50,SUCCESS
TX3,2026-12-01T10:00:00+00:00,0,SUCCESS
TX4,not-a-date,75,SUCCESS
TX5,2026-12-01T10:00:00+00:00,abc,SUCCESS
,2026-12-01T10:00:00+00:00,25,SUCCESS
TX6,2026-12-01T10:00:00+00:00,Infinity,SUCCESS
"""

    result = get_result(data)

    assert result["total_valid_amount"] == pytest.approx(100.0)
    assert result["valid_count"] == 1
    assert result["failed_count"] == 0


def test_latest_duplicate_is_retained():
    """Weight: 0.15 - Duplicate transaction handling with timezone offsets."""
    data = """tx_id,timestamp,amount,status
TX1,2026-12-01T15:00:00+05:00,100,SUCCESS
TX1,2026-12-01T10:30:00+00:00,250,SUCCESS
"""

    result = get_result(data)

    assert result["total_valid_amount"] == pytest.approx(250.0)
    assert result["valid_count"] == 1


def test_timezone_offsets_are_compared_correctly():
    """Weight: 0.25 - Actual chronological timezone comparison."""
    data = """tx_id,timestamp,amount,status
TX1,2026-12-01T10:00:00+00:00,100,SUCCESS
TX1,2026-12-01T09:30:00-02:00,250,SUCCESS
"""

    result = get_result(data)

    assert result["total_valid_amount"] == pytest.approx(250.0)
    assert result["valid_count"] == 1


def test_equal_timestamp_later_row_wins():
    """Weight: 0.05 - CSV order for equal timestamps."""
    data = """tx_id,timestamp,amount,status
TX1,2026-12-01T10:00:00+00:00,100,SUCCESS
TX1,2026-12-01T10:00:00+00:00,300,FAILED
"""

    result = get_result(data)

    assert result["valid_count"] == 0
    assert result["failed_count"] == 1


def test_timezone_without_offset_means_utc():
    """Weight: 0.05 - Naive timestamps are interpreted as UTC."""
    data = """tx_id,timestamp,amount,status
TX1,2026-12-01T10:00:00,100,SUCCESS
TX1,2026-12-01T09:30:00-02:00,250,SUCCESS
"""

    result = get_result(data)

    assert result["total_valid_amount"] == pytest.approx(250.0)
    assert result["valid_count"] == 1


def test_missing_file_is_handled_gracefully():
    """Weight: 0.05 - Expected input errors do not expose tracebacks."""
    process = subprocess.run(
        ["python3", str(APP), "/tmp/harbor_missing_input_file.csv"],
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert process.returncode != 0
    assert "Traceback" not in process.stderr
