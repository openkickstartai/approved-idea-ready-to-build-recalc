"""ReCalc - Redundant Computation Detector core engine."""
import time
import functools
from collections import defaultdict


class CallRecord:
    __slots__ = ("count", "total_time")

    def __init__(self):
        self.count = 0
        self.total_time = 0.0


class RedundancyTracker:
    """Tracks function calls and identifies redundant computations."""

    def __init__(self):
        self._records = defaultdict(lambda: defaultdict(CallRecord))

    def _make_key(self, args, kwargs):
        try:
            return repr((args, tuple(sorted(kwargs.items()))))
        except TypeError:
            return repr(tuple(id(a) for a in args))

    def track(self, func):
        """Decorator: wraps a function to record every call."""
        fname = getattr(func, "__qualname__", func.__name__)

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            key = self._make_key(args, kwargs)
            rec = self._records[fname][key]
            rec.count += 1
            start = time.perf_counter()
            result = func(*args, **kwargs)
            rec.total_time += time.perf_counter() - start
            return result

        return wrapper

    def report(self, threshold=1):
        """Return structured report of redundant computations."""
        findings = []
        for fname, calls in self._records.items():
            for key, rec in calls.items():
                if rec.count > threshold:
                    avg = rec.total_time / rec.count
                    wasted = avg * (rec.count - 1)
                    findings.append({
                        "function": fname,
                        "args_key": key[:80],
                        "total_calls": rec.count,
                        "redundant_calls": rec.count - 1,
                        "avg_ms": round(avg * 1000, 3),
                        "wasted_ms": round(wasted * 1000, 3),
                        "cache_benefit_pct": round(
                            (rec.count - 1) / rec.count * 100, 1
                        ),
                    })
        findings.sort(key=lambda x: x["wasted_ms"], reverse=True)
        total_wasted = sum(f["wasted_ms"] for f in findings)
        total_redundant = sum(f["redundant_calls"] for f in findings)
        funcs_hit = len({f["function"] for f in findings})
        return {
            "summary": {
                "functions_with_redundancy": funcs_hit,
                "total_redundant_calls": total_redundant,
                "total_wasted_ms": round(total_wasted, 3),
            },
            "findings": findings,
        }

    def print_report(self, threshold=1):
        """Print a human-readable redundancy report."""
        data = self.report(threshold)
        s = data["summary"]
        print(f"\n{'=' * 56}")
        print("  ReCalc - Redundant Computation Report")
        print(f"{'=' * 56}")
        print(f"  Redundant functions : {s['functions_with_redundancy']}")
        print(f"  Redundant calls     : {s['total_redundant_calls']}")
        print(f"  Wasted time         : {s['total_wasted_ms']:.3f} ms")
        print(f"{'=' * 56}")
        for f in data["findings"]:
            print(f"\n  -> {f['function']}")
            print(f"     Args   : {f['args_key']}")
            print(f"     Calls  : {f['total_calls']} total, "
                  f"{f['redundant_calls']} redundant")
            print(f"     Wasted : {f['wasted_ms']:.3f} ms  "
                  f"(cache saves {f['cache_benefit_pct']}%)")
        if not data["findings"]:
            print("\n  No redundant computations found.")
        print()

    def reset(self):
        """Clear all tracked data."""
        self._records.clear()
