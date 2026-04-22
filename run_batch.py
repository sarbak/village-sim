"""Multi-seed batch runner for robustness testing.

Runs N seeds per policy, computes median + confidence bands,
and exports both aggregated and single-seed (seed 42) data
to web/public/simulations.json.
"""

import json
import sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

from village_sim.model import VillageEconomy


class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, np.bool_):
            return bool(obj)
        return super().default(obj)


def run_single(seed, years, shock_year, scenario, policy):
    """Run one simulation, return key time series."""
    model = VillageEconomy(
        seed=seed, ai_shock_year=shock_year,
        ai_scenario=scenario, policy=policy,
    )
    for _ in range(years * 12):
        model.step()

    return {
        "seed": seed,
        "gdp": model.gdp_history,
        "unemployment": model.unemployment_history,
        "gini": model.gini_history,
        "avg_wage": model.wage_history,
        "social_stability": model.social_stability_history,
        "treasury": [g["treasury"] for g in model.gov_finance_history],
        "basket_q1": [b["q1"] for b in model.basket_affordability_history],
    }


def run_full(seed, years, shock_year, scenario, policy):
    """Run one simulation, return full data for JSON export."""
    model = VillageEconomy(
        seed=seed, ai_shock_year=shock_year,
        ai_scenario=scenario, policy=policy,
    )
    for _ in range(years * 12):
        model.step()

    n = len(model.gdp_history)
    monthly = {
        "month": list(range(1, n + 1)),
        "gdp": [round(v, 2) for v in model.gdp_history],
        "unemployment": [round(v, 4) for v in model.unemployment_history],
        "inflation": [round(v, 4) for v in model.inflation_history],
        "gini": [round(v, 4) for v in model.gini_history],
        "avg_wage": [round(v, 2) for v in model.wage_history],
        "social_stability": [round(v, 2) for v in model.social_stability_history],
        "b2b_volume": [round(v, 2) for v in model.b2b_volume_history],
        "consumer_spending": [round(v, 2) for v in model.consumer_spending_history],
        "savings_rate": [round(v, 4) for v in model.savings_rate_history],
        "confidence": [round(v, 4) for v in model.confidence_history],
    }

    annual = []
    for y in range(1, years + 1):
        s = model.get_annual_summary(y)
        if s:
            annual.append({
                k: round(float(v), 4) if isinstance(v, (float, np.floating)) else v
                for k, v in s.items()
            })

    return {
        "params": {
            "years": years, "seed": seed,
            "ai_shock_year": shock_year, "ai_scenario": scenario,
            "policy": policy,
        },
        "monthly": monthly,
        "sector_output": [{k: round(v, 2) for k, v in e.items()} for e in model.sector_output_history],
        "sector_employment": [{k: int(v) for k, v in e.items()} for e in model.sector_employment_history],
        "sector_productivity": [{k: round(v, 2) for k, v in e.items()} for e in model.sector_productivity_history],
        "sector_wages": [{k: round(v, 2) for k, v in e.items()} for e in model.sector_wage_history],
        "gov_finance": model.gov_finance_history,
        "ai_adoption": [{k: round(v, 4) for k, v in e.items()} for e in model.ai_adoption_history],
        "basket_affordability": model.basket_affordability_history,
        "annual_summaries": annual,
        "people": model.get_person_histories(),
    }


def compute_bands(runs, key):
    """Compute p10, median, p90 across runs for a time series."""
    arrays = np.array([r[key] for r in runs])
    return {
        "p10": np.percentile(arrays, 10, axis=0).tolist(),
        "median": np.percentile(arrays, 50, axis=0).tolist(),
        "p90": np.percentile(arrays, 90, axis=0).tolist(),
    }


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Multi-seed batch runner")
    parser.add_argument("--seeds", type=int, default=50, help="Number of seeds")
    parser.add_argument("--years", type=int, default=20)
    parser.add_argument("--shock-year", type=int, default=3)
    parser.add_argument("--scenario", default="full")
    parser.add_argument("--output", default="web/public/simulations.json")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()

    policies = ["gov_hiring", "ubi", "laissez_faire"]
    results = {}

    for policy in policies:
        print(f"\n{'='*50}")
        print(f"  {policy}: running {args.seeds} seeds...")
        print(f"{'='*50}")

        # Run batch for confidence bands
        batch_runs = []
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futures = {
                pool.submit(
                    run_single, seed, args.years, args.shock_year, args.scenario, policy
                ): seed
                for seed in range(1, args.seeds + 1)
            }
            for future in as_completed(futures):
                seed = futures[future]
                try:
                    result = future.result()
                    batch_runs.append(result)
                    if len(batch_runs) % 10 == 0:
                        print(f"  ... {len(batch_runs)}/{args.seeds} complete")
                except Exception as e:
                    print(f"  seed {seed} failed: {e}")

        # Compute bands
        bands = {}
        for key in ["gdp", "unemployment", "gini", "avg_wage", "social_stability", "treasury", "basket_q1"]:
            bands[key] = compute_bands(batch_runs, key)

        # Print summary
        final_idx = -1
        med_gdp = bands["gdp"]["median"][final_idx]
        med_unemp = bands["unemployment"]["median"][final_idx]
        med_gini = bands["gini"]["median"][final_idx]
        print(f"\n  {policy} median (p10-p90):")
        print(f"    GDP:    ${med_gdp:,.0f}  (${bands['gdp']['p10'][final_idx]:,.0f} - ${bands['gdp']['p90'][final_idx]:,.0f})")
        print(f"    Unemp:  {med_unemp:.1%}  ({bands['unemployment']['p10'][final_idx]:.1%} - {bands['unemployment']['p90'][final_idx]:.1%})")
        print(f"    Gini:   {med_gini:.3f}  ({bands['gini']['p10'][final_idx]:.3f} - {bands['gini']['p90'][final_idx]:.3f})")

        # Run seed 42 with full data for the article
        print(f"\n  Running seed 42 (full export)...")
        full_data = run_full(42, args.years, args.shock_year, args.scenario, policy)
        full_data["bands"] = {
            k: {stat: [round(v, 4) for v in vals] for stat, vals in v.items()}
            for k, v in bands.items()
        }
        full_data["batch_summary"] = {
            "n_seeds": args.seeds,
            "seed_range": [1, args.seeds],
        }

        # Check Strong Trap prevalence (for the article)
        # Strong Trap = final Gini > 0.55 AND final unemployment > 40%
        if policy == "gov_hiring":
            trap_count = sum(
                1 for r in batch_runs
                if r["gini"][-1] > 0.55 and r["unemployment"][-1] > 0.40
            )
            print(f"\n  Strong Trap prevalence: {trap_count}/{args.seeds} seeds")

        results[policy] = full_data

    # Write output
    print(f"\nWriting {args.output}...")
    with open(args.output, "w") as f:
        json.dump(results, f, cls=NpEncoder)

    size_mb = len(json.dumps(results, cls=NpEncoder)) / 1024 / 1024
    print(f"Done. Output: {size_mb:.1f} MB")


if __name__ == "__main__":
    main()
