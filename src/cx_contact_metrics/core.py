from dataclasses import dataclass
from collections import Counter

@dataclass(frozen=True)
class ContactRecord:
    channel: str
    handle_seconds: float
    resolved: bool
    contained: bool          # handled without a human agent
    cost: float
    experience: float | None = None   # 1..5 customer score, may be absent

    def __post_init__(self):
        if not self.channel:
            raise ValueError("channel is required")
        if self.handle_seconds is None or self.handle_seconds < 0:
            raise ValueError("handle_seconds must be >= 0")
        if self.cost is None or self.cost < 0:
            raise ValueError("cost must be >= 0")
        if self.experience is not None and not 1 <= self.experience <= 5:
            raise ValueError("experience must be 1..5")

def compute_metrics(records) -> dict:
    if not records:
        raise ValueError("at least one contact record is required")
    n = len(records)
    scored = [r.experience for r in records if r.experience is not None]
    return {
        "contacts": n,
        "avg_handle_seconds": round(sum(r.handle_seconds for r in records) / n, 1),
        "resolution_rate": round(sum(r.resolved for r in records) / n, 3),
        "containment_rate": round(sum(r.contained for r in records) / n, 3),
        "cost_per_contact": round(sum(r.cost for r in records) / n, 2),
        "experience_score": round(sum(scored) / len(scored), 2) if scored else None,
        "experience_coverage": round(len(scored) / n, 3),
        "channel_mix": dict(Counter(r.channel for r in records)),
    }

def _pct_change(before, after):
    if before in (0, None) or after is None:
        return None
    return round((after - before) / before * 100, 1)

def compare_before_after(before_records, after_records, min_sample=30) -> dict:
    before = compute_metrics(before_records)
    after = compute_metrics(after_records)
    caveats = [
        "Before/after is correlation, not proof the change caused the movement.",
        "Seasonality, campaigns, and team-size changes are not controlled here.",
    ]
    if before["contacts"] < min_sample or after["contacts"] < min_sample:
        caveats.append(
            f"Small sample (before={before['contacts']}, after={after['contacts']}, "
            f"minimum={min_sample}): treat deltas as directional only.")
    def mix(m):
        total = m["contacts"]
        return {ch: count / total for ch, count in m["channel_mix"].items()}
    channels = set(mix(before)) | set(mix(after))
    max_shift = max(abs(mix(before).get(c, 0) - mix(after).get(c, 0)) for c in channels)
    if max_shift > 0.15:
        caveats.append(
            f"Channel mix shifted by up to {round(max_shift * 100)} points: "
            "compare like-for-like channels before claiming improvement.")
    if after["experience_coverage"] < 0.3:
        caveats.append("Experience score coverage below 30% after the change: scores may be biased.")
    deltas = {
        "avg_handle_seconds_pct": _pct_change(before["avg_handle_seconds"], after["avg_handle_seconds"]),
        "resolution_rate_points": round(after["resolution_rate"] - before["resolution_rate"], 3),
        "containment_rate_points": round(after["containment_rate"] - before["containment_rate"], 3),
        "cost_per_contact_pct": _pct_change(before["cost_per_contact"], after["cost_per_contact"]),
        "experience_points": (round(after["experience_score"] - before["experience_score"], 2)
                              if before["experience_score"] is not None and after["experience_score"] is not None else None),
    }
    small = before["contacts"] < min_sample or after["contacts"] < min_sample
    if small or max_shift > 0.15:
        verdict = "inconclusive"
    elif deltas["cost_per_contact_pct"] is not None and deltas["cost_per_contact_pct"] < 0             and deltas["resolution_rate_points"] >= 0:
        verdict = "improved_on_cost_without_resolution_loss"
    else:
        verdict = "no_clear_improvement"
    return {"before": before, "after": after, "deltas": deltas,
            "caveats": caveats, "verdict": verdict}

def sample_period(contained_share, n=40, channel="chat"):
    records = []
    for i in range(n):
        contained = i < int(n * contained_share)
        records.append(ContactRecord(
            channel=channel,
            handle_seconds=180 if contained else 420,
            resolved=contained or i % 5 != 0,
            contained=contained,
            cost=1.50 if contained else 7.00,
            experience=4.5 if contained else 3.8))
    return records
