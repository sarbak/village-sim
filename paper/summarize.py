"""Print summary tables from paper_results.json."""
import json
import os

from scipy import stats

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paper_results.json")
d = json.load(open(RESULTS))
seeds = d["params"]["seeds"]
print(f"Seeds per cell: n={seeds}\n")

def fmt(cell, metric, scale=1.0, pct=False, prec=2):
    c = cell[metric]
    m, ci = c["mean"] * scale, c["ci95"] * scale
    if pct:
        return f"{m*100:5.1f}+-{ci*100:4.1f}%"
    if prec == 0:
        return f"{m:+7.0f}+-{ci:3.0f}"
    return f"{m:6.{prec}f}+-{ci:.{prec}f}"

print(f"{'policy':<14} {'GDP (K/mo)':<14} {'Unemp':<14} {'Gini':<15} {'Stab':<14} {'Treas (K)':<16} {'B.Q1':<13} {'B.Q4':<12}")
for sc in d["scenarios"]:
    print(f"\n--- scenario: {sc} ---")
    for pol in d["policies"]:
        c = d["cells"][f"{pol}|{sc}"]
        print(
            f"  {pol:<12} "
            f"{fmt(c,'gdp', 1/1000, prec=1):<14} "
            f"{fmt(c,'unemployment', pct=True):<14} "
            f"{fmt(c,'gini', prec=3):<15} "
            f"{fmt(c,'social_stability', prec=1):<14} "
            f"{fmt(c,'treasury', 1/1000, prec=0):<16} "
            f"{fmt(c,'basket_q1', prec=2):<13} "
            f"{fmt(c,'basket_q4', prec=2):<12}"
        )

# Pairwise significance tests at the 'full' scenario
print("\n\n=== Pairwise policy comparisons (Welch's t-test, 'full' scenario) ===")
for metric in ["gdp", "unemployment", "gini", "social_stability", "basket_q1"]:
    print(f"\n  {metric}:")
    for a, b in [("gov_hiring", "ubi"), ("gov_hiring", "laissez_faire"), ("ubi", "laissez_faire")]:
        xa = d["finals"][f"{a}|full"][metric]
        xb = d["finals"][f"{b}|full"][metric]
        t, p = stats.ttest_ind(xa, xb, equal_var=False)
        sig = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns"
        print(f"    {a:>14} vs {b:<14}  t={t:+7.2f}  p={p:.4g}  {sig}")

# Robustness: which policy "wins" each cell on multi-criteria
print("\n\n=== Policy rankings by metric x scenario ===")
for sc in d["scenarios"]:
    print(f"\n  {sc}:")
    for metric, direction in [("gdp", "max"), ("unemployment", "min"), ("gini", "min"),
                              ("social_stability", "min"), ("basket_q1", "max")]:
        best_pol, best_val = None, None
        for pol in d["policies"]:
            v = d["cells"][f"{pol}|{sc}"][metric]["mean"]
            if best_pol is None or (direction == "max" and v > best_val) or (direction == "min" and v < best_val):
                best_pol, best_val = pol, v
        print(f"    best {metric:<17} ({direction}): {best_pol}  ({best_val:.3f})")
