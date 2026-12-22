import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_contact_metrics.core import *

failures = []
def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond: failures.append(name)

r = compare_before_after(sample_period(0.2), sample_period(0.6))
check("before/after metrics computed", r["before"]["contacts"] == 40 and r["after"]["contacts"] == 40)
check("caveats always attached", len(r["caveats"]) >= 2)
check("small cherry-picked sample is inconclusive (bypass rejected)",
      compare_before_after(sample_period(0.2), sample_period(1.0, n=5))["verdict"] == "inconclusive")
check("channel mix shift is inconclusive",
      compare_before_after(sample_period(0.2, channel="voice"),
                           sample_period(0.6, channel="chat"))["verdict"] == "inconclusive")
m = compute_metrics([ContactRecord("chat", 100, True, True, 1.0, None)])
check("absent experience score handled", m["experience_score"] is None and m["experience_coverage"] == 0.0)
for label, make in [("empty period rejected", lambda: compute_metrics([])),
                    ("negative handle time rejected", lambda: ContactRecord("chat", -1, True, False, 1.0))]:
    try:
        make(); check(label, False)
    except ValueError:
        check(label, True)
print("GATE: " + ("PASS" if not failures else f"FAIL {failures}"))
sys.exit(0 if not failures else 1)
