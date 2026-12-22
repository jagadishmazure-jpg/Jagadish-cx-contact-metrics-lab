# CX Contact Metrics Lab

By Aventure Cloud

## Recruiter summary

Computes handle time, resolution rate, containment, cost per contact, and experience score for fictional NorthHarvest Care contacts, and compares before/after periods with explicit caveats so a small or mix-shifted sample cannot claim a win. Offline, deterministic, standard library only, fictional NorthHarvest Care data. 20 tests.

## Architecture

```mermaid
flowchart LR
  Contacts[Contact records] --> Metrics[AHT resolution containment cost experience]
  Metrics --> Compare[Before/after deltas]
  Compare --> Caveats[Caveats: sample size mix seasonality]
```

## How it works

Core logic lives in `src/cx_contact_metrics/core.py` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including bypass, reject, and absent-input cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
NorthHarvest Care (fictional) before/after contact metrics
before: contacts=40 AHT=372.0s resolution=0.85 containment=0.2 cost/contact=5.9 experience=3.94
after: contacts=40 AHT=276.0s resolution=0.925 containment=0.6 cost/contact=3.7 experience=4.22
Deltas: {'avg_handle_seconds_pct': -25.8, 'resolution_rate_points': 0.075, 'containment_rate_points': 0.4, 'cost_per_contact_pct': -37.3, 'experience_points': 0.28}
Verdict: improved_on_cost_without_resolution_loss
Caveat: Before/after is correlation, not proof the change caused the movement.
Caveat: Seasonality, campaigns, and team-size changes are not controlled here.
Cherry-picked small after-sample verdict: inconclusive
```

`python3 eval_gate.py`:

```text
PASS: before/after metrics computed
PASS: caveats always attached
PASS: small cherry-picked sample is inconclusive (bypass rejected)
PASS: channel mix shift is inconclusive
PASS: absent experience score handled
PASS: empty period rejected
PASS: negative handle time rejected
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # with PYTHONPATH=src, or uv run --with pytest python -m pytest -q
```

## Honest limits

Records are synthetic and deterministic. Real measurement needs agreed definitions, sampling, and statistical testing. Nothing is deployed.
