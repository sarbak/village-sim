"""Batch runner for the JASSS paper: 3 policies x 4 scenarios x N seeds.

Writes paper/paper_results.json with mean, SD, 95% CI, and per-seed finals
for every (policy, scenario) cell, plus time-series medians for the main
3-policy figure at the 'full' scenario.
"""

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

# Resolve repo root from this file's location so the script is runnable from anywhere.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from village_sim.model import VillageEconomy


POLICIES = ["gov_hiring", "ubi", "laissez_faire"]
SCENARIOS = ["partial", "full", "strong", "agi"]


def run_one(seed, years, shock_year, scenario, policy):
    m = VillageEconomy(
        seed=seed, ai_shock_year=shock_year,
        ai_scenario=scenario, policy=policy,
    )
    for _ in range(years * 12):
        m.step()

    # Average over final 12 months to smooth month-to-month noise
    tail = slice(-12, None)
    gdp_t = np.mean(m.gdp_history[tail])
    unemp_t = np.mean(m.unemployment_history[tail])
    gini_t = np.mean(m.gini_history[tail])
    wage_t = np.mean(m.wage_history[tail])
    infl_t = np.mean(m.inflation_history[tail])
    stab_t = np.mean(m.social_stability_history[tail])
    treas_t = np.mean([g["treasury"] for g in m.gov_finance_history[-12:]])
    basket_q1_t = np.mean([b["q1"] for b in m.basket_affordability_history[-12:]])
    basket_q4_t = np.mean([b["q4"] for b in m.basket_affordability_history[-12:]])

    return dict(
        seed=seed,
        scenario=scenario,
        policy=policy,
        gdp=gdp_t,
        unemployment=unemp_t,
        gini=gini_t,
        avg_wage=wage_t,
        inflation=infl_t,
        social_stability=stab_t,
        treasury=treas_t,
        basket_q1=basket_q1_t,
        basket_q4=basket_q4_t,
        # Full monthly series for the headline figure (full scenario only, to keep file small)
        gdp_ts=m.gdp_history if scenario == "full" else None,
        unemp_ts=m.unemployment_history if scenario == "full" else None,
        gini_ts=m.gini_history if scenario == "full" else None,
        stab_ts=m.social_stability_history if scenario == "full" else None,
    )


def summarize(vals):
    vals = np.asarray(vals, dtype=float)
    n = len(vals)
    mean = float(vals.mean())
    sd = float(vals.std(ddof=1)) if n > 1 else 0.0
    sem = sd / np.sqrt(n) if n > 1 else 0.0
    ci95 = 1.96 * sem
    return {
        "n": n,
        "mean": mean,
        "sd": sd,
        "sem": sem,
        "ci95": ci95,
        "p10": float(np.percentile(vals, 10)),
        "median": float(np.percentile(vals, 50)),
        "p90": float(np.percentile(vals, 90)),
    }


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--years", type=int, default=20)
    ap.add_argument("--shock-year", type=int, default=3)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=os.path.join(REPO_ROOT, "paper", "paper_results.json"))
    args = ap.parse_args()

    jobs = [
        (seed, args.years, args.shock_year, sc, pol)
        for sc in SCENARIOS
        for pol in POLICIES
        for seed in range(1, args.seeds + 1)
    ]
    print(f"Total jobs: {len(jobs)}  ({args.workers} workers)")

    t0 = time.time()
    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_one, *j) for j in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            results.append(fut.result())
            if i % 30 == 0:
                print(f"  {i}/{len(jobs)}  ({time.time()-t0:.1f}s)")
    print(f"done in {time.time()-t0:.1f}s")

    # Aggregate
    cells = {}  # (policy, scenario) -> summary
    for pol in POLICIES:
        for sc in SCENARIOS:
            rows = [r for r in results if r["policy"] == pol and r["scenario"] == sc]
            cell = {}
            for metric in [
                "gdp", "unemployment", "gini", "avg_wage", "inflation",
                "social_stability", "treasury", "basket_q1", "basket_q4",
            ]:
                cell[metric] = summarize([r[metric] for r in rows])
            cells[f"{pol}|{sc}"] = cell

    # Headline time series (full scenario) — median across seeds
    ts_full = {}
    for pol in POLICIES:
        rows = [r for r in results if r["policy"] == pol and r["scenario"] == "full"]
        gdp_ts = np.asarray([r["gdp_ts"] for r in rows])
        unemp_ts = np.asarray([r["unemp_ts"] for r in rows])
        gini_ts = np.asarray([r["gini_ts"] for r in rows])
        stab_ts = np.asarray([r["stab_ts"] for r in rows])
        ts_full[pol] = {
            "gdp": {
                "p10": np.percentile(gdp_ts, 10, axis=0).tolist(),
                "median": np.percentile(gdp_ts, 50, axis=0).tolist(),
                "p90": np.percentile(gdp_ts, 90, axis=0).tolist(),
            },
            "unemployment": {
                "p10": np.percentile(unemp_ts, 10, axis=0).tolist(),
                "median": np.percentile(unemp_ts, 50, axis=0).tolist(),
                "p90": np.percentile(unemp_ts, 90, axis=0).tolist(),
            },
            "gini": {
                "median": np.percentile(gini_ts, 50, axis=0).tolist(),
            },
            "social_stability": {
                "median": np.percentile(stab_ts, 50, axis=0).tolist(),
            },
        }

    # Per-seed finals for distribution plots / significance tests
    finals = {}
    for pol in POLICIES:
        for sc in SCENARIOS:
            rows = [r for r in results if r["policy"] == pol and r["scenario"] == sc]
            finals[f"{pol}|{sc}"] = {
                "gdp": [r["gdp"] for r in rows],
                "unemployment": [r["unemployment"] for r in rows],
                "gini": [r["gini"] for r in rows],
                "social_stability": [r["social_stability"] for r in rows],
                "treasury": [r["treasury"] for r in rows],
                "basket_q1": [r["basket_q1"] for r in rows],
            }

    out = {
        "params": vars(args),
        "policies": POLICIES,
        "scenarios": SCENARIOS,
        "cells": cells,
        "timeseries_full": ts_full,
        "finals": finals,
    }

    with open(args.out, "w") as f:
        json.dump(out, f, indent=None)
    size_mb = len(json.dumps(out)) / 1024 / 1024
    print(f"Wrote {args.out} ({size_mb:.1f} MB)")

    # Quick console summary
    print(f"\n=== Summary (mean, 95pct CI, n={args.seeds} seeds) ===")
    for sc in SCENARIOS:
        print(f"\n  scenario: {sc}")
        for pol in POLICIES:
            c = cells[f"{pol}|{sc}"]
            print(
                f"    {pol:14s}  "
                f"GDP={c['gdp']['mean']/1000:6.1f}K [{c['gdp']['ci95']/1000:.1f}]  "
                f"Unemp={c['unemployment']['mean']:.1%} [{c['unemployment']['ci95']:.1%}]  "
                f"Gini={c['gini']['mean']:.3f} [{c['gini']['ci95']:.3f}]  "
                f"Stab={c['social_stability']['mean']:4.1f} [{c['social_stability']['ci95']:.1f}]  "
                f"Treas={c['treasury']['mean']/1000:6.0f}K"
            )


if __name__ == "__main__":
    main()
