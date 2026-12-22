import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_contact_metrics.core import compare_before_after, sample_period

print("NorthHarvest Care (fictional) before/after contact metrics")
result = compare_before_after(sample_period(0.2), sample_period(0.6))
for label in ("before", "after"):
    m = result[label]
    print(f"{label}: contacts={m['contacts']} AHT={m['avg_handle_seconds']}s "
          f"resolution={m['resolution_rate']} containment={m['containment_rate']} "
          f"cost/contact={m['cost_per_contact']} experience={m['experience_score']}")
print("Deltas:", result["deltas"])
print("Verdict:", result["verdict"])
for caveat in result["caveats"]:
    print("Caveat:", caveat)
small = compare_before_after(sample_period(0.2), sample_period(1.0, n=5))
print("Cherry-picked small after-sample verdict:", small["verdict"])
