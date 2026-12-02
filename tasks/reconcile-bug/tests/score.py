
import json
import sys
from pathlib import Path


# Each test contributes a different amount to the total reward.
WEIGHTS = {
    "test_cli_and_status_filtering": 0.20,
    "test_status_case_and_whitespace": 0.10,
    "test_invalid_records_are_ignored": 0.15,
    "test_latest_duplicate_is_retained": 0.15,
    "test_timezone_offsets_are_compared_correctly": 0.25,
    "test_equal_timestamp_later_row_wins": 0.05,
    "test_timezone_without_offset_means_utc": 0.05,
    "test_missing_file_is_handled_gracefully": 0.05,
}


def calculate_reward(report):
    """Calculate reward using the individual pytest results."""
    tests = report.get("results", {}).get("tests", [])

    passed_tests = set()

    for test in tests:
        name = test.get("name", "")
        status = test.get("status", "").lower()

        # CTRF may include the test file or suite in the name.
        test_name = name.split("::")[-1]

        if status == "passed":
            passed_tests.add(test_name)

    reward = sum(
        weight
        for test_name, weight in WEIGHTS.items()
        if test_name in passed_tests
    )

    return round(min(reward, 1.0), 4)


def main():
    report_path = Path(sys.argv[1])
    reward_path = Path(sys.argv[2])

    reward = 0.0

    try:
        with report_path.open(encoding="utf-8") as file:
            report = json.load(file)

        reward = calculate_reward(report)

    except (OSError, json.JSONDecodeError, AttributeError, TypeError) as error:
        print(f"Could not calculate reward: {error}", file=sys.stderr)

    reward_path.parent.mkdir(parents=True, exist_ok=True)
    reward_path.write_text(f"{reward:.4f}\n", encoding="utf-8")

    print(f"Final weighted reward: {reward:.4f}")


if __name__ == "__main__":
    main()
