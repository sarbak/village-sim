# Village Economy Simulation

An agent-based model (ABM) of a 100-person, 9-sector village economy that simulates the impact of AI automation under three policy responses (job guarantee / UBI / laissez-faire). Built with [Mesa](https://mesa.readthedocs.io/) (Python) and visualized with Next.js + Recharts.

**Companion paper:** [`paper/paper_draft.md`](paper/paper_draft.md) — *Policy Dominance Under AI Labor Displacement: An Agent-Based Comparison of Job Guarantee, Universal Basic Income, and Laissez-Faire in a Closed Village Economy* (working paper, prepared for submission to JASSS).

## License

- **Code** is released under the **MIT License** (see [`LICENSE`](LICENSE)).
- **Paper, figures, tables, documentation, and simulation output data** are released under **CC BY 4.0** (see [`LICENSE-paper`](LICENSE-paper)).

## Reproducing the paper

The paper's numbers come from 360 simulations (3 policies × 4 AI severity scenarios × 30 seeds, 20 years each) with bit-for-bit reproducibility from fixed seeds.

```bash
# Pinned environment (Python 3.13; confirm `python3.13 --version`)
python3.13 -m venv venv
source venv/bin/activate
pip install -r requirements-paper.txt

# Regenerate paper/paper_results.json (~45s on 8 cores)
python paper/paper_batch.py --seeds 30 --workers 8

# Print all summary tables + pairwise Welch t-tests (what's in the paper)
python paper/summarize.py
```

The committed `paper/paper_results.json` was produced under the exact pins above. If your output differs, open an issue — it's either a dependency drift or a bug.

## Citation

If you use this model or paper, please cite:

```
Sarbak, E. (2026). Policy Dominance Under AI Labor Displacement:
An Agent-Based Comparison of Job Guarantee, Universal Basic Income,
and Laissez-Faire in a Closed Village Economy. Working paper.
https://github.com/sarbak/village-sim
```

## Quick Start

```bash
# Setup
python3 -m venv .venv
source .venv/bin/activate
pip install mesa numpy pandas matplotlib

# Run a single simulation (CLI)
python run.py --years 20 --seed 42 --ai-shock-year 3 --ai-scenario full

# Run the web dashboard
cd web
pnpm install
pnpm dev
# Then click "Regenerate" in the UI, or POST to /api/simulate
```

## Architecture

```
village_sim/
  sectors.py    # All constants, sector configs, I/O matrix, AI profiles
  agents.py     # Person, Firm, Government agent classes
  model.py      # VillageEconomy (Mesa Model) - step orchestration
  metrics.py    # GDP, Gini, unemployment, basket affordability, etc.
run.py          # CLI entry point with matplotlib plots
web/            # Next.js dashboard (visualizes simulations.json)
```

## Model Overview

### Agents

**100 People** (22-60 years old at start)
- Each has: sector, employer, wage, savings, skill level (0.7-1.3), age
- Monthly cycle: receive income -> consume (distributed to firms by sector) -> save -> search for jobs
- Unemployed receive benefits (duration-limited), then rely on savings
- Retire at 65, replaced by a 22-year-old with skill 0.7

**20 Firms** across 9 sectors (1-3 firms per sector)
- Each has: sector, employees, cash, price level, productivity
- Monthly cycle: produce -> collect revenue -> pay input costs (I/O matrix) -> pay wages & tax -> adjust price -> hire/fire decisions
- Hire when demand/capacity > 1.05 and cash > 3x monthly wage bill
- Fire when demand/capacity < 0.85 (with 6-month cooldown)
- Go bankrupt after 12 consecutive months of negative cash (except government firms)

**1 Government**
- Collects income tax (15%) and corporate tax (15% on profits)
- Pays unemployment benefits, procurement spending, employer-of-last-resort hiring
- Treasury starts at $50,000, can go negative (deficit spending)

### Sectors

| Sector | People | Firms | Productivity | Base Wage |
|--------|--------|-------|-------------|-----------|
| agriculture | 8 | 1 | $3,000 | $2,500 |
| manufacturing | 12 | 2 | $4,500 | $3,200 |
| retail | 22 | 3 | $3,500 | $2,800 |
| healthcare | 10 | 2 | $4,000 | $3,200 |
| education | 7 | 2 | $3,200 | $2,600 |
| finance | 6 | 2 | $3,500 | $3,500 |
| information | 8 | 2 | $4,500 | $4,000 |
| government | 15 | 1 | $3,500 | $3,000 |
| construction | 12 | 2 | $4,000 | $3,000 |

5 people start unemployed. Total: 100 people, 17 firms + 3 gov-related = 20 firms.

### Monthly Step Sequence

1. **Confidence update** - mean-reverting random walk, penalized by high Gini
2. **Savings investment** - 3% of aggregate positive savings recycled as firm B2B revenue (banking system proxy)
3. **Person.step()** for each person:
   - Receive income (wage after tax, or unemployment benefit)
   - Consume: budget = income * propensity_to_consume * confidence * inequality_penalty
   - Spending distributed across sectors using income-elastic weights (Engel's law)
   - Save: add income, subtract consumption, apply interest (0.3%/mo), enforce debt floor (-$1,000)
   - Job search: 30% base success * (1 - unemployment_rate), weighted by sector distance
4. **Firm.step()** for each firm:
   - Produce: capacity = employees * productivity * avg_skill * price * infrastructure_boost
   - Collect revenue: consumer + B2B, capped by per-capita limits for some sectors
   - Pay input costs: I/O matrix determines inter-sector purchases
   - Pay wages and corporate tax
   - Adjust price: +-1%/mo based on demand/capacity ratio, bounded [0.5, 2.0]
   - Hire/fire decisions based on 3-month smoothed demand/capacity
5. **Government.step()**:
   - Automatic stabilizers (tax rate adjusts with unemployment)
   - Government spending (baseline infrastructure + tax revenue recycling -> distributed to firms via I/O weights)
   - Policy-specific: employer-of-last-resort OR UBI payments
   - Retraining subsidies, policy interventions (extended benefits, wealth tax)
6. **Infrastructure multiplier**: government headcount boosts private sector productivity (construction +20%, healthcare/education +15%, agriculture +10%, manufacturing +5%)
7. **Metrics**: GDP, unemployment, inflation, Gini, social stability, basket affordability by quartile
8. **AI automation** (if shock active): S-curve adoption per sector, gradual productivity boost + worker displacement

### Circular Flow of Money

```
Person ---[wages]---> Person.savings
Person ---[consumption]---> Firm.consumer_revenue (by sector weights)
Person ---[income tax]---> Government.treasury
Firm ---[input costs]---> Other Firm.b2b_revenue (I/O matrix)
Firm ---[wages]---> Person (via employer link)
Firm ---[corporate tax]---> Government.treasury
Government ---[procurement]---> Firm.b2b_revenue (via I/O weights)
Government ---[unemployment benefits]---> Person.income
Government ---[UBI, if active]---> Person.savings + income
Banking ---[3% of deposits]---> Firm.b2b_revenue (investment proxy)
```

### AI Shock

AI automation applies after `ai_shock_year` (default: year 3 = month 36). Sector-specific S-curve adoption with two effects:
- **Productivity boost**: firm productivity ramps toward `max_boost * capability_multiplier`
- **Worker displacement**: derivative of S-curve determines monthly layoff probability

Four intensity levels: `partial`, `full`, `strong`, `agi`. Each has per-sector profiles defining max_boost, max_displacement, midpoint (months), and steepness.

Adoption order (earliest to latest): information -> finance -> education -> healthcare -> retail -> manufacturing -> construction -> agriculture -> government.

Capability multiplier grows 10%/year (compounding), representing successive AI model generations.

### Three Policy Responses

All share the same AI shock (full scenario). They differ in government response:

**`gov_hiring`** (default)
- Government hires unemployed when unemployment > 8% (absorbs 15%/month)
- Extended unemployment benefits (30% rate for months 7-18)
- Wealth tax on top 10% when Gini > 0.50
- Infrastructure multiplier from government employment
- Tax: 15% income, 15% corporate

**`ubi`**
- $1,000/month UBI to every person (employed and unemployed)
- Funded by 25% income tax (base 15% + 10% UBI surtax)
- No employer-of-last-resort hiring
- Extended benefits and wealth tax still apply

**`laissez_faire`**
- 10% income tax, 10% corporate tax
- Minimal unemployment benefits (3 months at half rate)
- No employer-of-last-resort, no UBI, no extended benefits, no wealth tax
- No automatic stabilizers (tax rate stays fixed)
- Government still does baseline infrastructure spending

## Key Constants (sectors.py)

### Consumer Behavior
- `CONSUMPTION_SAVINGS_FRACTION = 0.05` - can spend up to 5% of savings per month
- `INCOME_ELASTICITY` - Engel's law: agriculture=0.3 (necessity) to information=1.6 (luxury)
- `CONSUMER_SPENDING_WEIGHTS` - base allocation across sectors (retail=0.28 is largest)
- Propensity to consume: 0.80 (rich) to 0.95 (poor), inversely proportional to savings

### Firm Behavior
- `HIRE_THRESHOLD = 1.05` - hire when demand > 105% of capacity
- `FIRE_THRESHOLD = 0.85` - fire when demand < 85% of capacity
- `PRICE_CHANGE_MAX = 0.01` - prices move at most +-1%/month
- `PRICE_MIN = 0.5, PRICE_MAX = 2.0` - price level bounds

### Government
- `GOV_HIRE_TRIGGER = 0.08` - start hiring when unemployment > 8%
- `GOV_HIRE_RATE = 0.15` - absorb 15% of unemployed per month
- `GOV_BASELINE_SPENDING_RATE = 0.03` - 3% of GDP/month on infrastructure
- `GOV_SPENDING_FRACTION = 0.60` - 60% of tax revenue recycled as spending
- `UNEMPLOYMENT_BENEFIT_RATE = 0.40` - 40% of avg wage for 6 months
- `UNEMPLOYMENT_BENEFIT_RATE_EXTENDED = 0.30` - 30% for months 7-18
- `UBI_AMOUNT = 1000` - monthly UBI when active

### Macro
- `CONFIDENCE_VOLATILITY = 0.01` - random confidence shock standard deviation
- `GINI_CONFIDENCE_THRESHOLD = 0.40` - confidence penalty when Gini exceeds this
- `GDP_DROP_THRESHOLD = 0.20` - emergency brake freezes firing when GDP drops 20% from peak

### Sector Distance (Job Search Friction)
Workers searching for jobs prefer sectors "close" to their current sector:
- Same sector: weight 2.0
- Adjacent sector (distance 1): weight 0.7
- Far sector (distance 2): weight 0.4

Clusters: {information, finance, education}, {construction, manufacturing, agriculture}, {healthcare, education, retail}. Government is adjacent to all sectors.

### Consumer Basket
Monthly cost of a standard goods/services basket ($1,650 base):
- Food (agriculture): $300
- Goods (manufacturing): $200
- Shopping (retail): $400
- Medical (healthcare): $250
- Education: $100
- Financial services: $100
- Tech/internet (information): $150
- Housing (construction): $100
- Fees (government): $50

Adjusted by sector price levels. Affordability = monthly income / basket cost, reported by income quartile.

## Programmatic Usage

```python
from village_sim.model import VillageEconomy

# Create model
model = VillageEconomy(
    seed=42,
    ai_shock_year=3,       # AI shock starts at year 3
    ai_scenario="full",    # "partial", "full", "strong", "agi"
    policy="gov_hiring",   # "gov_hiring", "ubi", "laissez_faire"
)

# Run for 20 years (240 months)
for _ in range(240):
    model.step()

# Access results
print(f"Final GDP: ${model.gdp_history[-1]:,.0f}")
print(f"Unemployment: {model.unemployment_history[-1]:.1%}")
print(f"Gini: {model.gini_history[-1]:.3f}")
print(f"Treasury: ${model.gov_finance_history[-1]['treasury']:,.0f}")
print(f"Basket Q1: {model.basket_affordability_history[-1]['q1']:.2f}x")

# Monthly time series
df = model.get_monthly_dataframe()  # pandas DataFrame

# Agent-level snapshot
agents_df = model.get_agent_dataframe()

# Person life histories (compact columnar format)
people = model.get_person_histories()

# Annual summaries
for y in range(1, 21):
    summary = model.get_annual_summary(y)
    if summary:
        print(f"Year {y}: GDP=${summary['avg_gdp']:,.0f}, Unemp={summary['avg_unemployment']:.1%}")

# Government finance history (list of monthly snapshots)
for gf in model.gov_finance_history[-3:]:
    print(f"Rev={gf['revenue']:,.0f} Spend={gf['spending']:,.0f} Treasury={gf['treasury']:,.0f}")
```

## Output Format (simulations.json)

The web dashboard reads `web/public/simulations.json`. Structure:

```json
{
  "gov_hiring": { SimulationResult },
  "ubi": { SimulationResult },
  "laissez_faire": { SimulationResult }
}
```

Each `SimulationResult`:
```json
{
  "params": { "years": 20, "seed": 42, "ai_shock_year": 3, "ai_scenario": "full", "policy": "gov_hiring" },
  "monthly": {
    "month": [1, 2, ..., 240],
    "gdp": [...],
    "unemployment": [...],
    "inflation": [...],
    "gini": [...],
    "avg_wage": [...],
    "social_stability": [...],
    "b2b_volume": [...],
    "savings_rate": [...],
    "confidence": [...]
  },
  "sector_output": [{"agriculture": 1234, "manufacturing": 5678, ...}, ...],
  "sector_employment": [{"agriculture": 8, ...}, ...],
  "sector_productivity": [...],
  "sector_wages": [...],
  "gov_finance": [{"revenue": ..., "spending": ..., "treasury": ..., "ubi": ..., ...}, ...],
  "ai_adoption": [{"information": 0.05, "finance": 0.02, "_capability": 1.008}, ...],
  "basket_affordability": [{"q1": 0.95, "q2": 1.20, "q3": 1.80, "q4": 3.50, "basket_cost": 1650}, ...],
  "annual_summaries": [{"year": 1, "avg_gdp": ..., "avg_unemployment": ..., ...}, ...],
  "people": [{"id": 1, "initial_sector": "retail", "initial_age": 35, "wage_multiplier": 1.05, "h": {"sector": [...], "employed": [...], "wage": [...], "income": [...], "savings": [...], "skill": [...], "health": [...]}}, ...]
}
```

## Key Dynamics

1. **Demand destruction loop**: unemployment -> less consumption -> less firm revenue -> more firing -> more unemployment
2. **Infrastructure flywheel**: gov hiring -> more gov workers -> infrastructure boost -> higher private productivity -> more tax revenue -> more gov capacity to hire
3. **AI productivity paradox**: GDP grows but employment falls. The surplus accrues to firms and remaining workers while displaced workers lose income.
4. **Sector distance friction**: displaced knowledge workers (information, finance) struggle to find jobs in physical sectors (agriculture, construction), concentrating unemployment.
5. **Benefit cliff**: after 6-18 months (depending on policy), benefits expire. Workers must rely on savings or find work before reaching the -$1,000 debt floor.
6. **Price rigidity**: +-1%/month price changes mean firms can't quickly adjust to demand shocks, causing prolonged disequilibrium.

## Typical Results (Seed 42, Full AI, Year 3 Shock, 20 Years)

| Metric | Gov Hiring | UBI | Laissez-Faire |
|--------|-----------|-----|---------------|
| Final GDP | $853K/mo | $1,162K/mo | $870K/mo |
| Final Unemployment | 8.0% | 6.0% | 7.0% |
| Final Gini | 0.516 | 0.397 | 0.543 |
| Treasury | -$223K | -$3,564K | +$1,548K |
| Basket Q1 | 1.08x | 1.48x | 1.09x |
| Basket Q4 | 9.74x | 7.55x | 10.87x |

UBI produces the best equality and consumption outcomes but at enormous fiscal cost. Laissez-faire achieves fiscal surplus but highest inequality. Gov hiring is the middle path.
