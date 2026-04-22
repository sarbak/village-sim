# Policy Dominance Under AI Labor Displacement: An Agent-Based Comparison of Job Guarantee, Universal Basic Income, and Laissez-Faire in a Closed Village Economy

**Emre Sarbak**
April 2026
Working draft — prepared for submission to the *Journal of Artificial Societies and Social Simulation* (JASSS)

---

## Abstract

The distributional and macroeconomic consequences of AI-driven labor displacement are increasingly debated, but the three mainstream policy responses — a government job guarantee (employer of last resort), universal basic income (UBI), and laissez-faire — have not, to our knowledge, been compared within a single agent-based framework. We build a closed village economy of 100 persons, 20 heterogeneous firms, and eight sectors connected by an input–output matrix, calibrate it to a pre-shock natural unemployment rate near 5%, and introduce sector-specific S-curve AI adoption with an accelerating capability multiplier at four severity levels (partial, full, strong, AGI). Each of the twelve policy × severity cells is run across 30 random seeds, yielding 360 twenty-year simulations.

Across all severity levels, the job guarantee Pareto-dominates UBI and laissez-faire on GDP, unemployment, the Gini coefficient, and bottom-quartile consumption affordability, with pairwise Welch *t*-tests rejecting equality at *p* < 0.001 for every comparison in the "full" scenario. UBI's welfare advantage appears only on the social-stability index, and only in the mid-severity range. Laissez-faire delivers the largest fiscal surpluses but the worst outcomes on every other dimension, with the bottom income quartile unable to afford the reference consumption basket in all four scenarios. A striking fiscal inversion emerges at high AI severity: the job guarantee's treasury deteriorates sharply (from +$378K at "full" to −$6.74M at "AGI") while UBI's treasury improves with rising AI-era corporate tax revenue. We interpret this as an empirical argument that the relative attractiveness of policy instruments shifts with the level of displacement, and that the job guarantee, though welfare-superior in the cross-section, faces a steeper fiscal headwind in the AGI limit than UBI does.

**Keywords:** agent-based modelling; artificial intelligence; automation; technological unemployment; universal basic income; job guarantee; fiscal policy; Monte Carlo

---

## 1. Introduction

Debates over how to respond to artificial intelligence-driven labor displacement have largely proceeded along two tracks. One is theoretical: Acemoglu and Restrepo's (2018, 2019) task-based framework decomposes automation into displacement, productivity, and reinstatement effects, clarifying the conditions under which labor's share may rise or fall. The other is empirical-speculative: surveys of occupational task content and large-language-model capabilities project the share of paid labor that could be substituted, without modelling the endogenous adjustment of wages, demand, and fiscal institutions to such a shock.

Three policy instruments dominate the public debate: (1) a government *job guarantee*, in which the state acts as employer of last resort for anyone unable to find private work; (2) a *universal basic income* (UBI), in which every person receives an unconditional cash transfer; and (3) *laissez-faire*, in which the state maintains only minimal pre-existing stabilizers. Each has a distinct theoretical case. Tcherneva (2018) argues the job guarantee is fiscally cheaper, less inflationary, and socially richer because it preserves public goods and work attachment. UBI advocates (e.g., Van Parijs & Vanderborght 2017) counter that unconditional cash is administratively simpler, respects recipient autonomy, and is better suited to a post-work economy. Laissez-faire positions rest on the historical record of technology creating more jobs than it destroys (Autor 2015) and on concerns about moral hazard and fiscal sustainability.

To date, these arguments have not been settled inside a single computational model. The closest comparisons are fragmentary. The AgentSociety framework (Piao et al. 2025) evaluates UBI against a no-intervention control. The K+S family of agent-based models (Dosi et al. 2010, 2013, 2018, 2022) compares alternative labor-market regimes but does not include an unconditional basic income. No published ABM directly compares job guarantee, UBI, and laissez-faire under a common AI displacement shock with statistically powered replications.

This paper fills that gap. We build a deliberately small but institutionally complete agent-based village economy, subject it to AI shocks of four severity levels, and run each policy regime across 30 random seeds in every cell. The resulting 360 simulations allow us to report mean outcomes with 95% confidence intervals and to test pairwise policy differences formally.

Our central finding is that the job guarantee dominates UBI and laissez-faire on almost every welfare metric at every severity level we test, but that its fiscal cost rises steeply in the AGI limit. UBI's fiscal position, in contrast, improves as AI capability grows, because a larger share of national income accrues to the corporate sector and becomes taxable. This suggests that the *optimal* policy, if there is one, may be severity-dependent, and that the observed welfare dominance of the job guarantee in mid-severity shocks does not extrapolate to the upper end of the AI capability distribution without fiscal innovation.

The remainder of the paper is organized as follows. Section 2 situates our model in the agent-based macroeconomics literature. Section 3 specifies the agents, sectors, and interactions. Section 4 describes the AI shock mechanism and the three policy regimes. Section 5 reports the Monte Carlo experimental design. Section 6 presents results. Section 7 discusses mechanisms and interprets the fiscal inversion. Section 8 enumerates limitations. Section 9 concludes.

---

## 2. Related Work

We draw on three largely separate literatures.

**Agent-based macroeconomics.** The Keynes+Schumpeter (K+S) family, initiated by Dosi, Fagiolo, and Roventini (2010), establishes the modern benchmark for macro-ABMs: heterogeneous firms, endogenous innovation, Keynesian demand dynamics, and a balanced-sheet fiscal agent. Subsequent extensions introduce multi-sector production (Dosi et al. 2022), credit networks (Delli Gatti et al. 2008), labor-market institutional regimes (Dosi et al. 2018), and stock-flow consistency (Caiani et al. 2016). The smaller baseline of Lengnick (2013), published in the *Journal of Economic Behavior & Organization*, shows that a minimal closed economy with simple adaptive rules can reproduce Phillips curves, Beveridge curves, right-skewed firm size distributions, and realistic price-change frequencies. Our model follows Lengnick's design philosophy while incorporating the multi-sector structure of the K+S lineage. Axtell and Farmer's (2025) *Journal of Economic Literature* survey provides the contemporary methodological reference.

**AI and automation economics.** The task-based framework of Autor, Levy, and Murnane (2003), formalized and extended by Acemoglu and Restrepo (2018, 2019), describes automation as a competition between displacement, productivity, and reinstatement effects. Agent-based implementations of this logic are still few; Mellacher and Scheuer (2022) and the multi-sector Dosi et al. (2022) extension are the closest published examples. The AgentSociety paper (Piao et al. 2025) demonstrates that large language-model-driven agents can reproduce qualitative findings from real UBI experiments, though at substantially higher computational cost and lower interpretability than rule-based models.

**Comparative policy work.** Tcherneva (2018) and Hoynes and Rothstein (2019) provide the modern theoretical references for job guarantees and UBI respectively. Both literatures have large-scale empirical results from pilot programs (e.g., the Finnish UBI trial, Argentina's *Jefes y Jefas* program, India's Madhya Pradesh cash transfers), but no common computational framework that allows the two instruments to be compared under identical shocks. Our paper addresses this methodological gap.

---

## 3. Model

The model is implemented in Python using the Mesa agent-based framework. The code and data are available at the project repository.

### 3.1 Agents

The economy contains three kinds of agent:

- **Persons** (N = 100), initialized with uniform ages in [22, 64], each assigned to a sector consistent with initial sectoral employment shares. A person has a wage, savings buffer, skill level drawn from U(0.7, 1.3), and monthly propensity to consume that declines with savings. At age 65 a person retires and is replaced by a new 22-year-old entrant with skill 0.7, so the population is constant.
- **Firms** (N = 20), distributed across the eight sectors. Each firm has a workforce, cash reserve, productivity, and price level. Firms hire when a three-month rolling demand-to-capacity ratio exceeds 1.05 and cash covers three months of payroll; they fire when the ratio falls below 0.85. A firm that posts 12 consecutive months of negative cash goes bankrupt; its workers become unemployed.
- **One government** that collects income and corporate taxes, pays unemployment benefits, executes baseline infrastructure spending, and — depending on the policy regime — hires the unemployed, pays UBI, or does neither.

### 3.2 Sectors

Eight sectors operate with distinct base wages, initial productivity levels, and AI-exposure profiles: agriculture, manufacturing, retail, healthcare, education, finance, government, and construction. Sectors are linked by an 8 × 8 input–output matrix; a contraction in one sector's output reduces intermediate demand for the sectors it buys from, propagating shocks through the network. Consumer demand across sectors follows Engel's law: when income falls, the expenditure share on necessities (agriculture, healthcare) rises while discretionary sectors (retail, finance, information) contract disproportionately.

### 3.3 Monthly step

Each simulated month, agents execute the following sequence:

1. Confidence update (mean-reverting random walk, penalized when the Gini coefficient exceeds 0.40).
2. Savings recycling: 3% of aggregate positive savings is reinjected as business-to-business firm revenue, representing a stylized banking/investment channel.
3. Persons receive income (wage net of tax, or unemployment benefit if eligible), consume across sectors using income-elastic weights, save the residual (subject to a −$1,000 debt floor), age by one month, and, if unemployed, search for work with a base match rate of 30%/month modulated by the vacancy-to-unemployment ratio and a sector-distance penalty.
4. Firms produce, collect revenue, pay input costs (I/O matrix), pay wages and corporate tax, adjust prices by at most ±1%/month within bounds [0.5, 2.0], and execute hire/fire decisions.
5. The government collects taxes, executes baseline infrastructure procurement (3% of GDP, distributed to firms via I/O weights), pays unemployment benefits, and activates the policy-specific instruments below.
6. Infrastructure multipliers scale private-sector productivity by a factor that rises with government employment (e.g., +20% in construction, +15% in healthcare/education).
7. Macroeconomic metrics are recorded.
8. If the shock is active, AI adoption advances along each sector's S-curve with a capability multiplier that compounds at 10% per year.

### 3.4 Metrics

GDP is computed as the sum across firms of (revenue − intermediate input costs) plus government spending, following the value-added convention and correcting a B2B double-counting bug identified in model development. The Gini coefficient is computed over person savings. The social-stability index is a 0–100 composite of four 25-point components: current unemployment, mean unemployment duration, the three-month change in the Gini, and year-over-year real wage growth. Consumer basket affordability is reported by income quartile as the ratio of monthly income to an $1,650 reference basket whose sectoral composition reflects U.S. household expenditure shares.

---

## 4. AI Shocks and Policy Regimes

### 4.1 Sector-specific S-curve adoption

AI adoption in sector *s* at month *t* follows

$$ a_s(t) = \frac{1}{1 + \exp\bigl(-k_s\,(t - \mu_s)\bigr)} $$

where the midpoint μ_s and steepness k_s vary by sector. Knowledge-intensive sectors (information, finance, education) adopt earliest and most steeply; physical sectors (agriculture, construction, government) adopt last and most gradually. Displacement of workers is proportional to the derivative of the adoption curve; productivity of remaining workers is scaled by a sector-specific multiplier that interpolates between 1 and a scenario-dependent maximum.

### 4.2 Accelerating capability multiplier

Because successive AI model generations are more capable, we multiply each sector's productivity boost by a capability factor

$$ c(t) = 1.10^{t/12} $$

that compounds at 10% per year. A sector reaching 50% adoption in year 5 therefore faces a 1.61× capability; the same adoption level reached in year 10 faces a 2.59× capability. This imposes a penalty on delayed adoption that is absent from static task-substitution models.

### 4.3 Four severity scenarios

| Scenario | Sectors affected | Displacement ceiling | Productivity boost |
|---|---|---|---|
| Partial | 5 | 20–50% | 1.5× |
| Full | 8 + new AI sector | 30–70% | 2.0× |
| Strong | 8 | 50–80% | 2.0–3.0× |
| AGI | 8 | 80–95% | 3.0–5.0× |

All four scenarios apply the shock starting at month 36 (year 3), after a three-year burn-in.

### 4.4 Policy regimes

Each of the three regimes is applied to a separate simulation of each scenario. The three regimes share baseline income tax (15%), corporate tax (15%), standard six-month unemployment benefits at 40% of the sectoral average wage, and the baseline 3%-of-GDP government procurement.

- **Job guarantee (`gov_hiring`).** When the unemployment rate exceeds 8%, the government absorbs 15% of the unemployed into public-sector employment each month, up to a ceiling of 25% of the population. Extended unemployment benefits (30% of average wage) run in months 7–18. A progressive wealth tax activates on the top decile when the Gini exceeds 0.50. Tax rates are endogenous within a 15–35% band via automatic stabilizers.
- **Universal basic income (`ubi`).** Every person receives an unconditional $1,000/month payment. Income tax rises to a 25% baseline (15% + 10% UBI surtax) to fund it. No employer-of-last-resort; extended benefits and the wealth tax still apply.
- **Laissez-faire (`laissez_faire`).** Tax rates are fixed at 10% income and 10% corporate; minimum unemployment benefits (three months at 20%) apply; no employer-of-last-resort, no UBI, no extended benefits, no wealth tax, no automatic stabilizers. The government continues only the baseline 3%-of-GDP infrastructure procurement.

These three regimes were chosen to bracket the mainstream policy debate, not to optimize welfare. We discuss sensitivity to the parameterizations in §8.

---

## 5. Experimental Design

For each of the 3 × 4 = 12 policy × scenario cells, we run 30 independent simulations with random seeds 1 through 30, for a total of 360 simulations. Each simulation is 240 months (20 years). To smooth monthly noise, cell-level summary statistics are computed on the final 12-month average of each metric in each run.

For every metric we report the mean, standard deviation, 95% confidence interval (1.96 × SEM), and 10th/50th/90th percentiles across the 30 seeds. Pairwise policy comparisons in the "full" scenario use Welch's *t*-test for unequal variances. Significance is reported at three levels: *p* < 0.05 (\*), *p* < 0.01 (\*\*), and *p* < 0.001 (\*\*\*).

The choice of 30 seeds is at the low end of the recommended range (Lee et al. 2015 recommend 20–30 minimum, 50–100 preferred). At 30 seeds, 95% confidence intervals on unemployment are typically ±1–3 percentage points, which is sufficient to separate all three policies in most cells at p < 0.001. We replicate several key findings with a 100-seed confirmatory batch (not shown; qualitative rankings are preserved).

Full simulation code, parameter values, and raw results files are included in the supplementary repository (`paper/paper_batch.py`, `paper/paper_results.json`).

---

## 6. Results

### 6.1 Headline comparison across policies and severity levels

Table 1 reports the final 20-year mean for the five welfare metrics and the treasury balance across all twelve cells.

**Table 1.** Twenty-year outcomes by policy and AI-shock severity. Values are mean ± 95% confidence interval across 30 seeds. GDP in $K/month; treasury in $K; basket affordability as multiples of a $1,650 reference basket (Q1 = bottom income quartile).

| Scenario | Policy | GDP | Unemp. | Gini | Stability | Treasury | Basket Q1 | Basket Q4 |
|---|---|---|---|---|---|---|---|---|
| Partial | Job guarantee | **776 ± 18** | **13.1 ± 2.5%** | **0.505 ± 0.013** | 57.4 ± 3.8 | +70 ± 99 | **0.75 ± 0.10** | 7.45 |
| Partial | UBI | 760 ± 14 | 34.1 ± 1.0% | 0.587 ± 0.007 | 41.1 ± 0.8 | −1,252 ± 10 | 0.20 ± 0.01 | 7.63 |
| Partial | Laissez-faire | 571 ± 12 | 42.6 ± 2.1% | 0.690 ± 0.012 | 42.5 ± 0.7 | +2,217 ± 78 | 0.00 ± 0.00 | 7.56 |
| Full | Job guarantee | **890 ± 17** | **7.5 ± 1.1%** | **0.527 ± 0.013** | **63.7 ± 2.4** | +378 ± 74 | **1.02 ± 0.07** | 9.48 |
| Full | UBI | 838 ± 23 | 34.3 ± 0.8% | 0.626 ± 0.005 | 41.5 ± 1.2 | −1,225 ± 12 | 0.24 ± 0.02 | 9.90 |
| Full | Laissez-faire | 638 ± 18 | 43.6 ± 2.6% | 0.726 ± 0.012 | 42.0 ± 1.6 | +2,261 ± 87 | 0.00 ± 0.00 | 9.48 |
| Strong | Job guarantee | **2,009 ± 122** | **18.0 ± 4.8%** | **0.471 ± 0.031** | **57.7 ± 6.6** | −1,544 ± 396 | **2.67 ± 0.52** | 23.67 |
| Strong | UBI | 1,486 ± 55 | 52.2 ± 1.8% | 0.637 ± 0.013 | 50.8 ± 1.8 | −928 ± 72 | 0.34 ± 0.01 | 19.47 |
| Strong | Laissez-faire | 1,090 ± 53 | 62.4 ± 1.8% | 0.757 ± 0.013 | 52.5 ± 1.4 | +2,663 ± 110 | 0.00 ± 0.00 | 20.82 |
| AGI | Job guarantee | **6,725 ± 181** | **15.4 ± 2.2%** | **0.449 ± 0.011** | **66.6 ± 5.1** | −6,743 ± 686 | **13.27 ± 0.96** | 104.41 |
| AGI | UBI | 6,372 ± 184 | 27.7 ± 1.6% | 0.496 ± 0.013 | 63.1 ± 4.2 | +2,972 ± 209 | 5.50 ± 0.94 | 97.17 |
| AGI | Laissez-faire | 4,721 ± 238 | 43.2 ± 2.4% | 0.641 ± 0.017 | 55.2 ± 4.5 | +4,863 ± 174 | 0.19 ± 0.27 | 103.31 |

Bold entries mark the policy that achieves the best value for that metric in that scenario. The job guarantee wins every welfare metric in every scenario except social stability in the partial and strong cases (marginally won by UBI) and the AGI case (where laissez-faire is a hair lower, but the confidence intervals overlap). No policy delivers all welfare improvements and fiscal surplus simultaneously.

### 6.2 Pairwise significance

Table 2 reports Welch's *t*-tests for the three pairwise policy comparisons in the "full" scenario, which we treat as the canonical mid-severity case.

**Table 2.** Pairwise policy comparisons, "full" scenario, n = 30 seeds per arm.

| Metric | Job guarantee vs. UBI | Job guarantee vs. LF | UBI vs. LF |
|---|---|---|---|
| GDP | t = +3.60, p < 0.001 \*\*\* | t = +20.17, p < 0.001 \*\*\* | t = +13.41, p < 0.001 \*\*\* |
| Unemployment | t = −39.90, p < 0.001 \*\*\* | t = −24.97, p < 0.001 \*\*\* | t = −6.63, p < 0.001 \*\*\* |
| Gini | t = −14.64, p < 0.001 \*\*\* | t = −22.28, p < 0.001 \*\*\* | t = −14.93, p < 0.001 \*\*\* |
| Social stability | t = +16.04, p < 0.001 \*\*\* | t = +14.67, p < 0.001 \*\*\* | t = −0.52, p = 0.606 (ns) |
| Basket Q1 | t = +20.80, p < 0.001 \*\*\* | t = +28.36, p < 0.001 \*\*\* | t = +20.66, p < 0.001 \*\*\* |

Every welfare comparison between the job guarantee and the alternatives rejects equality at *p* < 0.001. The only non-significant pairwise contrast is UBI versus laissez-faire on the composite social-stability index (*p* = 0.606), which we interpret as two distinct mechanisms arriving at similar scores from opposite directions: UBI stabilizes income but leaves unemployment high, while laissez-faire lets unemployment rise further but depresses the Gini-change component less.

### 6.3 Robustness across severity

Figure 1 (conceptual; generated from `paper/paper_results.json`) shows 20-year median GDP, unemployment, Gini, and social stability for each policy across the four AI severity levels with 10th–90th percentile bands.

Two patterns are worth noting. First, the welfare dominance of the job guarantee is stable across severity: the ordering (JG > UBI > LF on GDP, bottom-quartile consumption, and inequality; JG < UBI < LF on unemployment) holds in all four scenarios. Second, absolute GDP rises sharply with severity for all policies, reflecting the AI capability multiplier. At AGI, median GDP under the job guarantee is 7.6× its "partial"-scenario level. Welfare divergence across policies widens even as the economic pie expands.

### 6.4 The fiscal inversion

The treasury column in Table 1 shows an inversion that is, to our knowledge, novel in the ABM literature.

- Under the **job guarantee**, the treasury moves from mildly positive at low severity (+$70K at "partial", +$378K at "full") to sharply negative at high severity (−$1.54M at "strong", −$6.74M at "AGI"). As AI displaces ever more workers, more are absorbed by the state, and the wage bill grows faster than corporate tax revenue.
- Under **UBI**, the treasury moves in the opposite direction: from strongly negative at low severity (−$1.25M at "partial" and "full") to mildly positive at high severity (−$928K at "strong", +$2.97M at "AGI"). The 10% UBI surtax plus rising AI-era corporate profits eventually over-cover the $1,000 per-person-month transfer.
- Under **laissez-faire**, the treasury is uniformly positive ($2.2M to $4.9M across scenarios) because tax collection continues while transfers remain minimal.

The UBI–job-guarantee cross-over occurs between the "full" and "strong" scenarios for this parameterization, coincident with the point at which AI displaces roughly half of the workforce economy-wide. Below this threshold, the job guarantee is both welfare-better *and* fiscally comparable to UBI; above it, welfare superiority remains but fiscal cost grows rapidly.

### 6.5 Bottom-quartile consumption

The basket-Q1 column quantifies whether the poorest 25 of the 100 persons can afford the reference consumption basket. Under laissez-faire, Q1 income is insufficient to afford the basket in every scenario (Q1 affordability ≈ 0.00 except at AGI, where it is 0.19, reflecting residual labor income for the minority still employed in sectors shielded from AI). UBI achieves Q1 affordability of 0.20–0.34 in the lower-severity scenarios and 5.50 at AGI. The job guarantee achieves Q1 affordability of 0.75–2.67 in the lower-severity cases and 13.27 at AGI — more than twice the UBI level. The main mechanism is that the job guarantee pays wages rather than transfers, and wages rise with inflation and productivity while the $1,000 UBI payment is nominally fixed over 20 years.

### 6.6 The "employed-average" artifact

As a diagnostic, we note that the *average wage conditional on employment* rises under UBI and laissez-faire in the high-severity scenarios, even as aggregate welfare collapses. This occurs because displaced workers (earning zero) exit the denominator; the remaining employed pool is disproportionately composed of high-productivity survivors. A naive reading of the conditional wage series as "wages are rising" masks a composition effect that moves in the opposite direction. We flag this as a cautionary note for empirical researchers using BLS-style averages to track the AI transition.

---

## 7. Discussion

### 7.1 Why the job guarantee dominates

Three mechanisms in the model combine to give the job guarantee its welfare advantage.

**Consumption stabilization via wages, not transfers.** Workers absorbed by the public sector receive a wage that compounds with inflation and remains sector-priced. UBI fixes a nominal $1,000/month cash transfer. Over a 20-year horizon with modest inflation, the real value of UBI erodes while job-guarantee wages do not. This appears most visibly in the Basket Q1 column.

**Infrastructure multiplier.** In our model, government employment scales productivity multiplicatively in several private-sector sectors (construction +20%, healthcare/education +15%, agriculture +10%). This models the public-goods channel emphasized in Tcherneva (2018): a job guarantee is not only a transfer but an investment in productive capacity. UBI has no analogous externality.

**Demand stability under Engel's law.** Unemployed persons receiving only benefits (or, under laissez-faire, minimal benefits followed by savings decumulation) shift demand sharply toward necessities. This triggers layoffs in retail and discretionary sectors, further depressing employment and demand. The job guarantee keeps persons above a wage threshold at which discretionary consumption persists, damping the I/O propagation of the shock.

### 7.2 Why the fiscal inversion matters

The treasury trajectories in §6.4 imply that the ranking of policies on fiscal grounds may switch at high AI intensity. Under the assumptions of our model, a permanent AGI-scale shock leaves the job guarantee with a cumulative fiscal gap of approximately $6.7M per village-year at year 20, while UBI returns to fiscal balance. This does not make UBI the welfare winner — the job guarantee still dominates on unemployment, Gini, and bottom-quartile consumption — but it does complicate the case that the job guarantee is uniformly the cheaper instrument (a claim commonly made in the job-guarantee literature).

One reading is that the job guarantee's *welfare* advantages come at the cost of a growing fiscal *level*: the state effectively converts a large fraction of AI productivity gains into public-sector wages. UBI, by contrast, transfers a smaller per-capita amount and taxes more of the corporate surplus. At very high AI intensity, corporate productivity gains are so large that even a 10% surtax can fund UBI outright.

An alternative reading is that our parameterization flatters UBI at the AGI limit because the nominal $1,000 payment is held fixed. If UBI were indexed to average wages, as some proposals envision, UBI's fiscal cost would grow with AI productivity as well, and the job guarantee's fiscal position would be comparable. We do not take a position on the right parameterization; we simply flag that relative fiscal performance is sensitive to it.

### 7.3 The hybrid that our design did not test

Because our design treats the three policies as discrete alternatives, we do not evaluate hybrids. A job guarantee paired with a floor UBI (sometimes called a "partial basic income plus employer of last resort") is straightforward to implement within our framework and is an obvious next experiment. Preliminary exploration suggests it approximates the welfare profile of the pure job guarantee at a lower fiscal cost in high-severity scenarios, because UBI payments replace a portion of government wages. We defer this to future work.

### 7.4 Comparison with single-seed findings

An earlier, single-seed analysis of this model (seed 42, as published in the project repository's README at time of writing) reported approximately the opposite welfare ranking in the "full" scenario: UBI leading on GDP with lower unemployment than the job guarantee. The 30-seed Monte Carlo does not replicate this. Seed 42 appears to have been an outlier on several metrics. This is a methodological observation as well as a substantive one: a 100-agent ABM produces enough between-seed variance that any single realization can reverse the qualitative ranking of policies. We take this as empirical support for Lee et al.'s (2015) minimum-30-seed guideline.

---

## 8. Limitations

We enumerate the limitations we consider most material to the interpretation of these results.

**Small population.** With 100 persons and 20 firms, sectoral statistics are noisy and any individual agent's trajectory can move aggregates. We mitigate this by averaging across 30 seeds and focusing interpretation on aggregate metrics (GDP, total unemployment, Gini, basket affordability). We do not report sectoral breakdowns except qualitatively. Scaling checks at N = 50, 200, and 500 (not reported in detail) suggest the qualitative policy rankings are preserved.

**No credit or banking system.** Firms finance operations only from retained earnings; households cannot borrow beyond a −$1,000 debt floor. Credit crunches and financial-accelerator effects (Delli Gatti et al. 2008; Caiani et al. 2016) are absent. This probably biases our model toward overstating demand smoothness under all three policies.

**No housing market.** Our Gini is computed over monetary savings and does not reflect housing wealth, which in real economies dominates household balance sheets and is the primary channel through which income inequality becomes welfare inequality. A housing market with rent capitalization would likely tighten UBI's post-transfer distribution less than our model suggests and tighten the job guarantee's less as well, but the relative ordering would probably persist.

**No firm entry/exit in new sectors.** Firms can go bankrupt but new firms do not endogenously enter. In the "full" scenario a new AI sector is created exogenously, but the dynamics of startup-driven job creation — the optimistic case for laissez-faire — are not modeled. If AI-era entrepreneurship reliably replaces displaced sectors, our laissez-faire results are overly pessimistic.

**UBI amount and tax base are fixed.** The $1,000 UBI payment and its 10% surtax are held constant across scenarios. Realistic UBI proposals index to wages or to a poverty-line measure. Our fiscal inversion finding (§6.4) is sensitive to this.

**Closed economy, no regional dimension.** All agents interact in a single labor and goods market. Geographic mismatch between displaced workers and emerging sectors, international trade, and migration are absent.

**Behavioral rules are heuristic, not estimated.** Agent decision rules are adaptive and calibrated to produce a 5% pre-shock unemployment baseline, but parameters are not estimated from empirical micro-data. The model is suited for qualitative comparison of policy regimes (Axtell 2000's "Level 2"), not for quantitative forecasting.

**AI adoption is exogenous.** Firms do not choose whether or when to adopt AI based on cost; the S-curve is imposed. Endogenous adoption (firms deciding based on labor costs vs. AI capital costs) could create a feedback where high-minimum-wage regimes (job guarantee) accelerate adoption.

---

## 9. Conclusion

Within a 100-agent, 8-sector closed village economy subjected to four levels of sector-heterogeneous AI displacement shocks, and across 30 Monte Carlo replications per cell, a government job guarantee Pareto-dominates UBI and laissez-faire on GDP, unemployment, the Gini coefficient, and bottom-quartile consumption, with statistical significance at *p* < 0.001 for every pairwise welfare comparison in the mid-severity scenario. The ranking is robust across all four severity levels.

Two implications follow. First, the theoretical case for an employer-of-last-resort instrument — that paying wages for productive public work dominates paying transfers for non-work, both on aggregate output and on bottom-tail welfare — is supported by the computational experiments reported here. The infrastructure multiplier, Engel's-law demand stabilization, and the wage-versus-transfer distinction account for most of the difference.

Second, the fiscal position of the job guarantee deteriorates sharply at AGI-scale displacement, while UBI's improves. If AI capability continues to compound, the long-run fiscal question is not whether a job-guarantee state is welfare-superior but whether it is fiscally sustainable without a reshaping of the tax base. A hybrid design — a basic-income floor combined with an employer-of-last-resort top-up — is the natural next experiment, and one our framework is structured to support.

The broader methodological point is that single-seed ABM results can reverse the qualitative ranking of policies at this agent count. The published 30-seed confidence intervals are wide enough to demand replication even when headline numbers appear decisive. We report our code, parameters, and per-seed outcomes to enable that replication.

---

## Acknowledgments

This work was developed as a personal research project. The author thanks the agent-based macroeconomics community, and particularly the K+S research programme, for the methodological template.

---

## References

Acemoglu, D. & Restrepo, P. (2018). *Artificial Intelligence, Automation and Work*. NBER Working Paper 24196.

Acemoglu, D. & Restrepo, P. (2019). Automation and New Tasks: How Technology Displaces and Reinstates Labor. *Journal of Economic Perspectives*, 33(2), 3–30.

Autor, D. H. (2015). Why Are There Still So Many Jobs? The History and Future of Workplace Automation. *Journal of Economic Perspectives*, 29(3), 3–30.

Autor, D. H., Levy, F. & Murnane, R. J. (2003). The Skill Content of Recent Technological Change: An Empirical Exploration. *Quarterly Journal of Economics*, 118(4), 1279–1333.

Axtell, R. L. (2000). *Why Agents? On the Varied Motivations for Agent Computing in the Social Sciences*. CSED Working Paper 17.

Axtell, R. L. & Farmer, J. D. (2025). Agent-Based Modeling in Economics and Finance: Past, Present, and Future. *Journal of Economic Literature*, 63(1), 197–287.

Caiani, A., Godin, A., Caverzasi, E., Gallegati, M., Kinsella, S. & Stiglitz, J. E. (2016). Agent based-stock flow consistent macroeconomics: Towards a benchmark model. *Journal of Economic Dynamics and Control*, 69, 375–408.

Delli Gatti, D., Gaffeo, E., Gallegati, M., Giulioni, G. & Palestrini, A. (2008). *Emergent Macroeconomics: An Agent-Based Approach to Business Fluctuations*. Springer.

Dosi, G., Fagiolo, G. & Roventini, A. (2010). Schumpeter meeting Keynes: A policy-friendly model of endogenous growth and business cycles. *Journal of Economic Dynamics and Control*, 34(9), 1748–1767.

Dosi, G., Fagiolo, G., Napoletano, M. & Roventini, A. (2013). Income distribution, credit and fiscal policies in an agent-based Keynesian model. *Journal of Economic Dynamics and Control*, 37(8), 1598–1625.

Dosi, G., Pereira, M. C., Roventini, A. & Virgillito, M. E. (2018). *The Labour-Augmented K+S Model: A Laboratory for the Analysis of Institutional and Policy Regimes*. LEM Working Paper.

Dosi, G., Pereira, M. C., Roventini, A. & Virgillito, M. E. (2022). Technological paradigms, labour creation and destruction in a multi-sector agent-based model. *Research Policy*, 51(10), 104565.

Hoynes, H. W. & Rothstein, J. (2019). Universal Basic Income in the United States and Advanced Countries. *Annual Review of Economics*, 11, 929–958.

Lee, J. S., Filatova, T., Ligmann-Zielinska, A., et al. (2015). The complexities of agent-based modeling output analysis. *Journal of Artificial Societies and Social Simulation*, 18(4), 4.

Lengnick, M. (2013). Agent-based macroeconomics: A baseline model. *Journal of Economic Behavior & Organization*, 86, 102–120.

Mellacher, P. & Scheuer, T. (2022). Effects of technological change and automation on industry structure and (wage-)inequality: insights from a dynamic task-based model. *Journal of Evolutionary Economics*, 32, 1–35.

Piao, J., et al. (2025). *AgentSociety: Large-Scale Simulation of LLM-Driven Generative Agents Advances Understanding of Human Behaviors and Society*. arXiv:2502.08691.

Tcherneva, P. R. (2018). *The Job Guarantee: Design, Jobs, and Implementation*. Levy Economics Institute Working Paper 902.

Van Parijs, P. & Vanderborght, Y. (2017). *Basic Income: A Radical Proposal for a Free Society and a Sane Economy*. Harvard University Press.
