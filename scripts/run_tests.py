"""Offline evaluation harness.

Usage:
    python -m scripts.run_tests
"""

import json
import os
from typing import List, Dict

from app.core import generate_sop


TESTS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "tests.json")


def load_tests() -> List[Dict]:
    with open(TESTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def run_test_case(test: Dict) -> bool:
    test_id = test.get("id", "<no-id>")
    user_input = test["input"]
    sop_type = test.get("sop_type", "general")
    expected_contains = test.get("expected_contains", [])

    print(f"Running {test_id} ...", end=" ")

    try:
        output = generate_sop(user_input, sop_type=sop_type)
    except Exception as e:
        print(f"ERROR ({e})")
        return False

    passed = True
    lower_out = output.lower()
    for substring in expected_contains:
        if substring.lower() not in lower_out:
            passed = False
            print(f"FAIL (missing: {substring!r})")
            return False

    if passed:
        print("OK")
    return passed


def main() -> None:
    tests = load_tests()
    total = len(tests)
    passed = 0

    print(f"Loaded {total} tests from {TESTS_FILE}\n")

    for test in tests:
        if run_test_case(test):
            passed += 1

    rate = (passed / total * 100.0) if total else 0.0
    print(f"\nPassed {passed}/{total} tests ({rate:.1f}% pass rate)")


if __name__ == "__main__":
    main()
