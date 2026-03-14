"""CLI entry point for the village economy simulation."""

import argparse
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

from village_sim.model import VillageEconomy


def parse_args():
    parser = argparse.ArgumentParser(description="Village Economy Simulation")
    parser.add_argument("--years", type=int, default=20, help="Number of years to simulate")
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    parser.add_argument("--no-plots", action="store_true", help="Skip plot generation")
    parser.add_argument("--output-dir", type=str, default="./output", help="Output directory")
    parser.add_argument("--ai-shock-year", type=int, default=None, help="Year to apply AI shock")
    parser.add_argument("--ai-scenario", choices=["partial", "full", "strong", "agi"], default=None,
                        help="AI automation scenario (partial, full, strong, agi)")
    return parser.parse_args()


def run_simulation(years, seed=None, ai_shock_year=None, ai_scenario=None):
    model = VillageEconomy(seed=seed, ai_shock_year=ai_shock_year, ai_scenario=ai_scenario)
    total_months = years * 12

    for month in range(total_months):
        model.step()

        # Annual summary
        if (month + 1) % 12 == 0:
            year = (month + 1) // 12
            summary = model.get_annual_summary(year)
            if summary:
                print(f"\n{'='*60}")
                print(f"  Year {summary['year']} Summary")
                print(f"{'='*60}")
                print(f"  GDP (avg monthly):    ${summary['avg_gdp']:>12,.0f}")
                print(f"  GDP (end of year):    ${summary['end_gdp']:>12,.0f}")
                print(f"  Unemployment:         {summary['avg_unemployment']:>11.1%}")
                print(f"  Inflation (YoY):      {summary['avg_inflation']:>11.1%}")
                print(f"  Gini coefficient:     {summary['avg_gini']:>11.3f}")
                print(f"  Average wage:         ${summary['avg_wage']:>12,.0f}")
                print(f"  Social stability:     {summary['avg_social_stability']:>11.1f}/100")

                if ai_shock_year and year == ai_shock_year:
                    print(f"  >>> AI SHOCK APPLIED ({ai_scenario}) <<<")

    return model


def create_plots(model, output_dir, years):
    months = np.arange(1, len(model.gdp_history) + 1)
    month_labels = months / 12  # convert to years for x-axis

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.suptitle(f"Village Economy Simulation — {years} Years", fontsize=14, fontweight="bold")

    # GDP
    ax = axes[0, 0]
    ax.plot(month_labels, model.gdp_history, color="#2563eb", linewidth=1.5)
    ax.set_title("GDP (Monthly)")
    ax.set_xlabel("Year")
    ax.set_ylabel("$")
    ax.ticklabel_format(style="plain", axis="y")
    if model.ai_shock_year:
        ax.axvline(x=model.ai_shock_year, color="red", linestyle="--", alpha=0.7, label="AI Shock")
        ax.legend()

    # Unemployment
    ax = axes[0, 1]
    unemp_pct = [u * 100 for u in model.unemployment_history]
    ax.plot(month_labels, unemp_pct, color="#dc2626", linewidth=1.5)
    ax.set_title("Unemployment Rate")
    ax.set_xlabel("Year")
    ax.set_ylabel("%")
    ax.axhline(y=5, color="gray", linestyle=":", alpha=0.5)
    if model.ai_shock_year:
        ax.axvline(x=model.ai_shock_year, color="red", linestyle="--", alpha=0.7)

    # Inflation
    ax = axes[0, 2]
    infl_pct = [i * 100 for i in model.inflation_history]
    ax.plot(month_labels, infl_pct, color="#f59e0b", linewidth=1.5)
    ax.set_title("Inflation (YoY)")
    ax.set_xlabel("Year")
    ax.set_ylabel("%")
    ax.axhline(y=2, color="gray", linestyle=":", alpha=0.5)
    if model.ai_shock_year:
        ax.axvline(x=model.ai_shock_year, color="red", linestyle="--", alpha=0.7)

    # Sector output (stacked area)
    ax = axes[1, 0]
    sector_names = list(model.sector_output_history[0].keys()) if model.sector_output_history else []
    if sector_names:
        sector_data = {s: [] for s in sector_names}
        for entry in model.sector_output_history:
            for s in sector_names:
                sector_data[s].append(entry.get(s, 0))
        # Only plot sectors that exist throughout
        valid_sectors = [s for s in sector_names if len(sector_data[s]) == len(month_labels)]
        colors = plt.cm.Set3(np.linspace(0, 1, len(valid_sectors)))
        bottom = np.zeros(len(month_labels))
        for i, s in enumerate(valid_sectors):
            values = np.array(sector_data[s])
            ax.fill_between(month_labels, bottom, bottom + values, label=s, color=colors[i], alpha=0.8)
            bottom += values
        ax.set_title("Sector Output")
        ax.set_xlabel("Year")
        ax.set_ylabel("$")
        ax.legend(fontsize=7, loc="upper left", ncol=2)

    # Gini
    ax = axes[1, 1]
    ax.plot(month_labels, model.gini_history, color="#7c3aed", linewidth=1.5)
    ax.set_title("Gini Coefficient")
    ax.set_xlabel("Year")
    ax.set_ylabel("Gini")
    ax.axhline(y=0.40, color="red", linestyle=":", alpha=0.5, label="Inequality threshold")
    ax.legend(fontsize=8)
    if model.ai_shock_year:
        ax.axvline(x=model.ai_shock_year, color="red", linestyle="--", alpha=0.7)

    # Social Stability
    ax = axes[1, 2]
    ax.plot(month_labels, model.social_stability_history, color="#059669", linewidth=1.5)
    ax.set_title("Social Stability Index")
    ax.set_xlabel("Year")
    ax.set_ylabel("Index (0-100)")
    ax.axhline(y=40, color="orange", linestyle=":", alpha=0.5, label="Low stability")
    ax.axhline(y=25, color="red", linestyle=":", alpha=0.5, label="Critical")
    ax.set_ylim(0, 100)
    ax.legend(fontsize=8)
    if model.ai_shock_year:
        ax.axvline(x=model.ai_shock_year, color="red", linestyle="--", alpha=0.7)

    plt.tight_layout()
    plot_path = os.path.join(output_dir, "simulation.png")
    plt.savefig(plot_path, dpi=150, bbox_inches="tight")
    print(f"\nPlot saved to {plot_path}")
    plt.close()


def export_csv(model, output_dir):
    df = model.get_monthly_dataframe()
    csv_path = os.path.join(output_dir, "monthly_data.csv")
    df.to_csv(csv_path, index=False)
    print(f"Monthly data exported to {csv_path}")

    agent_df = model.get_agent_dataframe()
    agent_csv = os.path.join(output_dir, "agent_data.csv")
    agent_df.to_csv(agent_csv, index=False)
    print(f"Agent data exported to {agent_csv}")


def main():
    args = parse_args()
    os.makedirs(args.output_dir, exist_ok=True)

    print(f"Village Economy Simulation")
    print(f"  Years: {args.years}")
    print(f"  Seed: {args.seed or 'random'}")
    if args.ai_shock_year:
        print(f"  AI Shock: Year {args.ai_shock_year} ({args.ai_scenario})")
    from village_sim import sectors as S_mod
    print(f"  Population: {S_mod.TOTAL_PEOPLE} people, {S_mod.TOTAL_FIRMS} firms")

    model = run_simulation(
        years=args.years,
        seed=args.seed,
        ai_shock_year=args.ai_shock_year,
        ai_scenario=args.ai_scenario,
    )

    if not args.no_plots:
        create_plots(model, args.output_dir, args.years)

    export_csv(model, args.output_dir)
    print("\nDone.")


if __name__ == "__main__":
    main()
