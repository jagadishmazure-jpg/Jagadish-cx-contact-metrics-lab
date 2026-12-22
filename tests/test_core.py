import pytest
from cx_contact_metrics.core import *

def rec(**kw):
    base = dict(channel="chat", handle_seconds=300, resolved=True, contained=False,
                cost=6.0, experience=4.0)
    base.update(kw); return ContactRecord(**base)

def test_metrics_basic():
    m = compute_metrics([rec(), rec(handle_seconds=100, contained=True, cost=2.0, experience=5.0)])
    assert m["contacts"] == 2 and m["avg_handle_seconds"] == 200.0
    assert m["containment_rate"] == 0.5 and m["cost_per_contact"] == 4.0
    assert m["experience_score"] == 4.5
def test_resolution_rate():
    m = compute_metrics([rec(resolved=True), rec(resolved=False), rec(resolved=True), rec(resolved=True)])
    assert m["resolution_rate"] == 0.75
def test_absent_experience_excluded_with_coverage():
    m = compute_metrics([rec(experience=None), rec(experience=4.0)])
    assert m["experience_score"] == 4.0 and m["experience_coverage"] == 0.5
def test_all_experience_absent():
    m = compute_metrics([rec(experience=None)])
    assert m["experience_score"] is None and m["experience_coverage"] == 0.0
def test_channel_mix_counted():
    m = compute_metrics([rec(channel="chat"), rec(channel="voice"), rec(channel="chat")])
    assert m["channel_mix"] == {"chat": 2, "voice": 1}
def test_empty_records_rejected():
    with pytest.raises(ValueError): compute_metrics([])
def test_reject_negative_handle_time():
    with pytest.raises(ValueError): rec(handle_seconds=-1)
def test_reject_experience_out_of_range():
    with pytest.raises(ValueError): rec(experience=6)
def test_absent_cost_rejected():
    with pytest.raises(ValueError): rec(cost=None)
def test_before_after_improvement():
    r = compare_before_after(sample_period(0.2), sample_period(0.6))
    assert r["verdict"] == "improved_on_cost_without_resolution_loss"
    assert r["deltas"]["containment_rate_points"] > 0
    assert r["deltas"]["cost_per_contact_pct"] < 0
def test_caveats_always_present():
    r = compare_before_after(sample_period(0.2), sample_period(0.6))
    assert any("correlation" in c for c in r["caveats"])
    assert any("Seasonality" in c for c in r["caveats"])
def test_small_sample_inconclusive():
    # Bypass attempt: cherry-picked tiny after-sample cannot claim a win.
    r = compare_before_after(sample_period(0.2, n=40), sample_period(1.0, n=5))
    assert r["verdict"] == "inconclusive"
    assert any("Small sample" in c for c in r["caveats"])
def test_channel_mix_shift_inconclusive():
    r = compare_before_after(sample_period(0.2, channel="voice"), sample_period(0.6, channel="chat"))
    assert r["verdict"] == "inconclusive"
    assert any("Channel mix" in c for c in r["caveats"])
def test_low_experience_coverage_caveat():
    after = [rec(experience=5.0)] + [rec(experience=None) for _ in range(39)]
    r = compare_before_after(sample_period(0.2), after)
    assert any("coverage" in c for c in r["caveats"])
def test_no_improvement_verdict():
    r = compare_before_after(sample_period(0.6), sample_period(0.2))
    assert r["verdict"] == "no_clear_improvement"
def test_deltas_handle_time_direction():
    r = compare_before_after(sample_period(0.2), sample_period(0.6))
    assert r["deltas"]["avg_handle_seconds_pct"] < 0
def test_min_sample_configurable():
    r = compare_before_after(sample_period(0.2, n=10), sample_period(0.6, n=10), min_sample=5)
    assert r["verdict"] == "improved_on_cost_without_resolution_loss"
def test_sample_period_deterministic():
    assert compute_metrics(sample_period(0.5)) == compute_metrics(sample_period(0.5))
def test_contained_cheaper_than_human():
    m = compute_metrics(sample_period(1.0))
    assert m["cost_per_contact"] == 1.5 and m["containment_rate"] == 1.0
def test_compare_rejects_empty_period():
    with pytest.raises(ValueError): compare_before_after([], sample_period(0.5))
