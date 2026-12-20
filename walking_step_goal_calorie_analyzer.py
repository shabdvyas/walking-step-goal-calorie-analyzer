#!/usr/bin/env python3
"""
Walking Step Goal & Calorie Analyzer
Converts daily steps into distance, calories and active minutes, and builds a safe weekly step-goal progression from your current average.

Author: Shabd Vyas — AI Engineer
Website: https://shabdvyas.in
LinkedIn: https://www.linkedin.com/in/shabdvyas

Stdlib only. Run `python3 walking_step_goal_calorie_analyzer.py` for a non-interactive demo.
Note: calorie figures are estimates; general wellness guidance only.
"""
from __future__ import annotations

import argparse
import math
import statistics
from dataclasses import dataclass, field
from typing import Iterable, Sequence


# ---------------------------------------------------------------------------
# Small shared helpers (kept dependency-free on purpose)
# ---------------------------------------------------------------------------

def clamp(value: float, low: float, high: float) -> float:
    """Return *value* limited to the inclusive [low, high] range."""
    return max(low, min(high, value))


def pct(part: float, whole: float) -> float:
    """Percentage of *part* in *whole*; 0.0 when whole is zero."""
    return 0.0 if whole == 0 else 100.0 * part / whole


def inr(amount: float) -> str:
    """Format an amount in Indian style, e.g. Rs 12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = int(round(abs(amount)))
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}Rs {s}"


def num(value: float, digits: int = 1) -> str:
    """Compact number formatting without trailing noise."""
    return f"{value:,.{digits}f}"


def bar(label: str, value: float, maximum: float, width: int = 28) -> str:
    """One ASCII bar row, scaled against *maximum*."""
    filled = 0 if maximum <= 0 else int(round(width * clamp(value / maximum, 0, 1)))
    return f"  {label:<26} {'#' * filled}{'.' * (width - filled)} {num(value)}"


def score_band(score: float) -> str:
    """Human label for a 0-100 score."""
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 55:
        return "Fair - room to improve"
    if score >= 40:
        return "Needs attention"
    return "Action needed"


def mean(values: Sequence[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def median(values: Sequence[float]) -> float:
    return statistics.median(values) if values else 0.0


@dataclass
class Report:
    """Structured result returned by analyze()."""

    title: str
    rows: list[tuple[str, str]] = field(default_factory=list)
    chart: list[tuple[str, float]] = field(default_factory=list)
    score: float = 0.0
    recommendations: list[str] = field(default_factory=list)

    def render(self) -> str:
        lines = ["=" * 68, self.title, "=" * 68]
        for key, value in self.rows:
            lines.append(f"  {key:<34} {value}")
        if self.chart:
            lines.append("-" * 68)
            top = max(v for _, v in self.chart) or 1.0
            lines.extend(bar(k, v, top) for k, v in self.chart)
        lines.append("-" * 68)
        lines.append(f"  Overall score: {self.score:.0f}/100  ({score_band(self.score)})")
        if self.recommendations:
            lines.append("  Recommendations:")
            lines.extend(f"   - {r}" for r in self.recommendations)
        return "\n".join(lines)


def validate_positive(**values: float) -> None:
    """Raise ValueError naming the first non-positive input."""
    for name, value in values.items():
        if value is None or (isinstance(value, (int, float)) and value < 0):
            raise ValueError(f"{name} must not be negative, got {value!r}")


def analyze(weight_kg: float = 68, height_cm: float = 172,
            recent_steps=None, target_steps: int = 10000) -> Report:
    """Analyse recent step counts and plan progression to a target."""
    steps = recent_steps or [4200, 5100, 3800, 6200, 5400, 8900, 4700]
    validate_positive(weight_kg=weight_kg, height_cm=height_cm)
    stride_m = height_cm * 0.00414  # ~0.414 x height, in metres
    avg = mean(steps)
    distance_km = avg * stride_m / 1000
    # Walking burns roughly 0.75 kcal per kg per km at moderate pace.
    calories = distance_km * weight_kg * 0.75
    active_min = avg / 100  # ~100 steps/min moderate pace
    rows = [("Average daily steps", f"{avg:,.0f}"),
            ("Best day", f"{max(steps):,} steps"),
            ("Distance per day", f"{distance_km:.2f} km"),
            ("Calories from walking", f"{calories:.0f} kcal/day"),
            ("Active minutes", f"{active_min:.0f} min/day"),
            ("Weekly distance", f"{distance_km * 7:.1f} km")]
    chart = [(f"Day {i + 1}", s) for i, s in enumerate(steps)]
    goal = avg
    week = 0
    plan = []
    while goal < target_steps and week < 12:
        goal = min(target_steps, goal * 1.10)
        week += 1
        plan.append(f"week {week}: {goal:,.0f}")
    rows.append(("Progression to target", ", ".join(plan) or "already there"))
    consistency = pct(sum(1 for s in steps if s >= avg * 0.8), len(steps))
    score = clamp(pct(avg, target_steps) * 0.7 + consistency * 0.3, 0, 100)
    recs = ["Increase by about 10% per week to avoid shin/knee overload.",
            "Three 10-minute walks after meals match one 30-minute walk for health.",
            "Add 2,000 steps by walking during calls and short errands."]
    return Report("Walking step analysis", rows, chart, score, recs)


def demo_reports() -> list[Report]:
    return [analyze(),
            analyze(weight_kg=55, height_cm=160,
                    recent_steps=[9500, 10200, 8800, 11000, 9900, 12400, 9100]),
            analyze(recent_steps=[2100, 1800, 2600, 1900, 2300, 3100, 2000])]

def demo() -> None:
    """Run built-in example scenarios (no keyboard input needed)."""
    print("Walking Step Goal & Calorie Analyzer - demo scenarios\n")
    for report in demo_reports():
        print(report.render())
        print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Converts daily steps into distance, calories and active minutes, and builds a safe weekly step-goal progression from your current average.")
    parser.add_argument("--demo", action="store_true",
                        help="run the built-in demo (this is also the default)")
    parser.parse_args()
    demo()


if __name__ == "__main__":
    main()
