"""Tests for ReCalc redundant computation detector."""
import json
import sys
import subprocess
import tempfile
import time
from pathlib import Path

from recalc import RedundancyTracker


def test_detects_redundant_calls():
    tracker = RedundancyTracker()

    @tracker.track
    def square(x):
        return x * x

    square(5)
    square(5)
    square(5)

    report = tracker.report()
    assert report["summary"]["total_redundant_calls"] == 2
    assert report["summary"]["functions_with_redundancy"] == 1
    f = report["findings"][0]
    assert f["total_calls"] == 3
    assert f["redundant_calls"] == 2
    assert f["cache_benefit_pct"] == 66.7


def test_distinct_args_not_flagged():
    tracker = RedundancyTracker()

    @tracker.track
    def add(a, b):
        return a + b

    add(1, 2)
    add(3, 4)
    add(5, 6)

    report = tracker.report()
    assert report["summary"]["total_redundant_calls"] == 0
    assert len(report["findings"]) == 0


def test_wasted_time_calculated():
    tracker = RedundancyTracker()

    @tracker.track
    def slow():
        time.sleep(0.01)
        return 42

    slow()
    slow()

    report = tracker.report()
    f = report["findings"][0]
    assert f["redundant_calls"] == 1
    assert f["wasted_ms"] >= 5.0
    assert f["cache_benefit_pct"] == 50.0


def test_ranked_by_wasted_time():
    tracker = RedundancyTracker()

    @tracker.track
    def fast(x):
        return x

    @tracker.track
    def slow(x):
        time.sleep(0.005)
        return x

    for _ in range(3):
        fast(1)
        slow(1)

    report = tracker.report()
    assert report["summary"]["functions_with_redundancy"] == 2
    assert report["findings"][0]["function"] == "slow"


def test_cli_json_output():
    script = tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    )
    script.write(
        "def fib(n):\n"
        "    return n if n < 2 else fib(n - 1) + fib(n - 2)\n"
        "fib(10)\n"
    )
    script.close()
    try:
        result = subprocess.run(
            [sys.executable, "cli.py", script.name, "--json"],
            capture_output=True, text=True, timeout=30,
        )
        assert result.returncode == 0, result.stderr
        data = json.loads(result.stdout)
        assert "summary" in data
        assert "findings" in data
        assert data["summary"]["total_redundant_calls"] > 0
    finally:
        Path(script.name).unlink(missing_ok=True)


def test_reset_clears_data():
    tracker = RedundancyTracker()

    @tracker.track
    def inc(x):
        return x + 1

    inc(1)
    inc(1)
    assert tracker.report()["summary"]["total_redundant_calls"] == 1

    tracker.reset()
    report = tracker.report()
    assert report["summary"]["total_redundant_calls"] == 0
    assert report["summary"]["functions_with_redundancy"] == 0
