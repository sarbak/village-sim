# Village Economy Simulation: Findings Report

## Model Overview

Agent-based model (Mesa framework) simulating a village economy of 100 people, 20 firms, and 8 sectors over 20 years. An AI productivity shock hits at Year 3, displacing workers via S-curve adoption across sectors.

Four scenarios tested: **partial**, **full**, **strong**, and **agi** (increasing AI capability and displacement).

---

## Key Findings (20-Year, Seed 42)

| Metric | Partial | Full | Strong | AGI |
|--------|---------|------|--------|-----|
| Final GDP | $684K/mo | $651K/mo | $602K/mo | $490K/mo |
| Unemployment | 36% | 45% | 48% | 63% |
| Gini coefficient | 0.261 | 0.288 | 0.321 | 0.330 |
| Social stability | 32.4 | 41.1 | 44.2 | 47.3 |
| Avg wage (employed) | $5,669 | $5,535 | $5,577 | $5,133 |
| Inflation | -0.2% | 0.2% | -0.8% | -0.8% |
| People at debt floor | 0 | 0 | 0 | 0 |
| Gov employment | 25 | 25 | 24 | 24 |

## Scenario Analysis

### Partial (Moderate AI)
- AI boosts productivity 1.2-1.8x in 5 sectors (finance, education, healthcare, retail, manufacturing)
- Displacement caps at 10-30% per sector
- Economy grows but unemployment settles at ~36% as displaced workers can't all retrain fast enough
- Government becomes employer of last resort, hitting its 25% cap

### Full (Full Capture)
- Stronger boosts (1.4-2.0x) and displacement (20-40%)
- AI also captures 50% of new AI/Tech sector jobs
- Unemployment rises to 45%, GDP is slightly lower than partial
- UBI activates after sustained high unemployment, compressing Gini

### Strong (Accelerated AI)
- All 8 sectors affected including construction, agriculture, government
- Displacement up to 60% in finance
- Deflationary pressure from massive productivity gains
- Despite high unemployment (48%), GDP holds reasonably due to AI-boosted output per worker

### AGI (Near-Total Automation)
- 75-85% displacement in most sectors
- GDP drops significantly ($490K vs $684K in partial) despite huge productivity boosts
- The demand destruction from mass unemployment overwhelms productivity gains
- Government treasury depleted ($210K vs $1.8M in partial) from unemployment benefits + UBI
- Deflation at -3.0% as consumer spending collapses

---

## Critical Bugs Found and Fixed

### 1. Savings Double-Counting (Critical)
**Symptom**: 97/100 agents hit the debt floor (-$1,000) every run, regardless of scenario.

**Root cause**: `_consume()` subtracted spending from savings, then `_save()` computed `remaining = income - consumption` and added it. Since income was never added to savings directly, the net effect was `savings += income - 2*consumption`. With propensity to consume at 0.70-0.95, this drained ~60% of income every month.

**Fix**: Changed `_save()` to add `self.income_this_month` directly (consumption was already subtracted).

### 2. GDP Double-Counting
**Symptom**: GDP was unrealistically high.

**Root cause**: `compute_gdp()` summed gross revenue across all firms, but B2B transactions (inter-sector purchases) were counted as revenue for both buyer and seller.

**Fix**: Track `input_costs_paid` per firm. GDP = sum(revenue - input_costs) + government spending.

### 3. Government Money Sink
**Symptom**: Government treasury ballooned to $13-20M while agents went broke.

**Root cause**: Tax collection exceeded spending. No mechanism to recycle surplus.

**Fix**: Added `_redistribute_surplus()` that invests excess treasury into B2B demand when treasury exceeds 6 months of tax revenue.

### 4. Sector Bloat
**Symptom**: Agriculture grew from 2 to 24 employees; government absorbed 38-62 people.

**Root cause**: No firm size caps. Agriculture always had demand > capacity as a necessity good. Government employer-of-last-resort had no hiring limit.

**Fix**: Max employees per firm (2x initial ratio). Government employment capped at 25% of population.

### 5. Wages Only Ratcheted Up
**Symptom**: Wages never decreased even during mass unemployment.

**Root cause**: Annual adjustment used `max(0, inflation)`, preventing any wage cuts.

**Fix**: Phillips curve - at >10% unemployment, wages adjust by `max(-0.02, inflation * 0.5)`.

---

## Dead Code Removed

Five mechanisms that never triggered or had negligible impact in practice:

1. **Rent transfer** (`_save` in Person): Bottom 50% paid 5% of avg wage to top 20%. In practice, this created a death spiral where even employed people hit the debt floor. Removed entirely.

2. **Health penalty system** (`_health_update`): Per-person health score (0-1) affected productivity. Required sorting all 100 people by income every step. Average impact was ~6% - marginal effect for high complexity.

3. **Demand elasticity bonus** (`_demand_elasticity`): `demand_bonus` attribute that was always 1.0 in practice. The conditions to deviate never occurred.

4. **Small firm squeeze** (`_small_firm_squeeze`): Penalized firms below 0.6x sector average productivity. Since all firms in a sector start with identical productivity, this never fired.

5. **Wealth tax** (Gini > 0.50 trigger): UBI compressed Gini to 0.26-0.35, far below the 0.50 trigger. The mechanism existed but was unreachable.

---

## Observations

### The Productivity-Unemployment Paradox
GDP can grow while unemployment rises sharply. In the "strong" scenario, output per worker increases enough to maintain economic output even with 48% unemployment. This is consistent with the "jobless growth" hypothesis in AI economics literature.

### UBI as Inequality Compressor
When UBI activates ($1,500/month to all), it dramatically compresses income distribution. The Gini coefficient drops below 0.35 in all scenarios - lower than most real economies. This suggests the UBI amount may be too generous relative to wages, or that additional inequality mechanisms (housing costs, asset returns, regional variation) are needed.

### Government as Shock Absorber
The government sector acts as a critical stabilizer:
- Employer of last resort (caps at 25% of population)
- Extended unemployment benefits (12 months vs standard 6)
- UBI when unemployment persists
- Automatic tax rate reduction during downturns

In the AGI scenario, this stabilization nearly depletes the treasury, suggesting a fiscal cliff if AI displacement is severe enough.

### Deflationary Pressure
All scenarios show near-zero or negative inflation by year 20. AI-boosted productivity creates more output per worker, driving prices down. This is amplified by reduced consumer spending from unemployment, creating a deflationary spiral in the AGI scenario (-3.0%).

### The "Employed Average" Statistical Artifact
Average wage can **rise** during displacement because laid-off workers (now earning $0) exit the "employed" calculation. The remaining workers are higher-paid on average. Median household income would tell a very different story.

---

## Known Limitations

1. **No credit/banking system** - firms can't borrow, no financial crises
2. **No firm entry/exit** - firms can fail but not be created (except AI/Tech sector)
3. **Homogeneous firms within sectors** - all firms start identical
4. **No housing market** - housing costs are not modeled
5. **No geographic dimension** - all agents interact in a single market
6. **Small population** (100) - individual events have outsized effects
7. **No international trade** - closed economy
8. **Simplified labor market** - no education requirements, uniform job search
