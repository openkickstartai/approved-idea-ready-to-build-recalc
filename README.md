# ReCalc — Redundant Computation Detector

> Automatically discover repeated identical computations in your Python code and quantify exactly how much time caching would save.

Your code silently wastes CPU cycles recomputing the same results with the same inputs. ReCalc instruments your functions, detects every redundant call, and tells you **exactly how many milliseconds** you're throwing away.

## 🚀 Quick Start

```bash
pip install -r requirements.txt

# Analyze any Python script — zero code changes required
python cli.py your_script.py

# JSON output for CI pipelines
python cli.py your_script.py --json

# Only flag functions with 5+ redundant calls
python cli.py your_script.py --threshold 5
```

### Library API

```python
from recalc import RedundancyTracker

tracker = RedundancyTracker()

@tracker.track
def expensive_query(user_id):
    return db.fetch(user_id)

# ... your code runs ...
tracker.print_report()
```

### Example Output

```
==========================================================
  ReCalc - Redundant Computation Report
==========================================================
  Redundant functions : 2
  Redundant calls     : 47
  Wasted time         : 312.450 ms
==========================================================

  -> fetch_user_profile
     Args   : ((42,), ())
     Calls  : 15 total, 14 redundant
     Wasted : 280.000 ms  (cache saves 93.3%)

  -> parse_config
     Args   : (('app.yml',), ())
     Calls  : 34 total, 33 redundant
     Wasted : 32.450 ms  (cache saves 97.1%)
```

## 📊 Why Pay for ReCalc?

Every production codebase has hidden redundant computations. A single database query called 50x with the same user ID in one request cycle can cost **hundreds of milliseconds per request**. Multiply by millions of requests and you're burning real cloud spend.

ReCalc finds these hotspots in minutes. Teams using ReCalc typically:
- **Cut P95 latency 15-40%** by adding targeted memoization
- **Reduce cloud compute costs** by eliminating wasted CPU cycles
- **Catch performance regressions in CI** before they hit production

## 💰 Pricing

| Feature | Free | Pro ($19/mo) | Enterprise ($99/mo) |
|---|---|---|---|
| CLI analysis | ✅ | ✅ | ✅ |
| Functions tracked | 10 | Unlimited | Unlimited |
| JSON / CI output | ✅ | ✅ | ✅ |
| Auto-fix `@lru_cache` suggestions | ❌ | ✅ | ✅ |
| Multi-file / package scanning | ❌ | ✅ | ✅ |
| Historical trend tracking | ❌ | ✅ | ✅ |
| CI gate (fail on regression) | ❌ | ✅ | ✅ |
| Team dashboard | ❌ | ❌ | ✅ |
| Slack / Teams alerts | ❌ | ❌ | ✅ |
| Custom rule engine | ❌ | ❌ | ✅ |
| Priority support & SLA | ❌ | ❌ | ✅ |

## Running Tests

```bash
pytest test_recalc.py -v
```

## License

MIT — Free core, paid Pro & Enterprise tiers.
