# Village Economy Simulation: Modeling AI Labor Displacement in a Closed Agent-Based Economy

## Abstract

This paper describes the design and calibration of an agent-based model (ABM) simulating the macroeconomic effects of AI-driven labor displacement in a closed village economy. The model comprises 100 heterogeneous persons, 20 firms across 8 sectors, and a government agent operating automatic fiscal stabilizers. AI adoption follows sector-specific S-curves with an accelerating capability multiplier, producing displacement trajectories ranging from partial knowledge-worker automation to full artificial general intelligence. Key feedback mechanisms include Engel's law demand elasticity, inequality-driven confidence spirals, inter-industry multiplier chains via an input-output matrix, and vacancy-dependent job search. Four scenario profiles (partial, full, strong, AGI) are tested against six policy instruments. The model is implemented in the Mesa ABM framework for Python and calibrated to produce a 5% natural unemployment baseline before AI shocks are introduced.

---

## 1. Introduction

Standard macroeconomic models struggle to capture the distributional and behavioral dynamics of technological unemployment. Computable general equilibrium (CGE) models assume representative agents and market clearing; dynamic stochastic general equilibrium (DSGE) models impose rational expectations and log-linear approximations around steady states. Neither framework naturally accommodates heterogeneous adaptation speeds, cascading demand failures, or the nonlinear confidence effects that characterize rapid labor displacement.

Agent-based modeling offers a complementary approach. By specifying behavioral rules at the individual level and allowing aggregate outcomes to emerge from interaction, ABMs can represent:

- **Heterogeneous exposure**: workers differ in sector, tenure, age, savings, and retraining capacity.
- **Nonlinear feedback**: inequality spirals, demand destruction thresholds, and confidence cascades arise endogenously.
- **Path dependence**: the sequence of firm failures, hiring freezes, and policy responses matters as much as equilibrium endpoints.
- **Bounded rationality**: agents use heuristic decision rules rather than solving intertemporal optimization problems.

This simulation does not claim predictive accuracy for any real economy. Its purpose is to identify qualitative dynamics, tipping points, and policy sensitivities under stylized but internally consistent conditions.

---

## 2. Model Design

### 2.1 Population

The economy contains three agent types:

| Agent Type | Count | Role |
|---|---|---|
| Person | 100 | Labor supply, consumption, saving, job search |
| Firm | 20 | Production, employment, pricing, investment |
| Government | 1 | Taxation, transfers, stabilizer policies |

Persons are initialized with ages uniformly distributed between 22 and 64. Upon reaching age 65, a person retires and is replaced by a new 22-year-old entrant, maintaining a constant population. Each person belongs to one sector based on their current or most recent employment.

Firms are distributed across 8 sectors with counts roughly proportional to sectoral employment shares. Each firm tracks its own revenue, costs, workforce, capacity, and pricing decisions independently.

### 2.2 Sectors

The economy comprises 8 sectors:

| Sector | Description | Relative Wage | AI Exposure |
|---|---|---|---|
| Agriculture | Food production | Low | Medium |
| Manufacturing | Goods production | Medium | High |
| Retail | Distribution and sales | Low | High |
| Healthcare | Medical services | High | Medium |
| Education | Human capital formation | Medium | Medium |
| Finance | Financial intermediation | High | Very High |
| Government | Public services | Medium | Low |
| Construction | Physical infrastructure | Medium | Low-Medium |

Sectors are linked by an 8x8 input-output (I/O) matrix specifying intermediate demand coefficients. When output falls in one sector, reduced intermediate purchases propagate through the I/O chain, generating multiplier effects that amplify or dampen the initial shock depending on sectoral linkages.

### 2.3 Agent Behavior

**Person agents** execute the following steps each tick (1 tick = 1 month):

1. **Earn income**: receive wage from employer (if employed) or unemployment benefits (if eligible).
2. **Pay taxes**: income tax is deducted at the prevailing rate.
3. **Consume**: allocate disposable income to consumption following Engel's law elasticities (necessities first, then discretionary goods).
4. **Save**: residual income after consumption enters a savings buffer.
5. **Search for work**: if unemployed, attempt to match with vacancies (vacancy-dependent matching).
6. **Age**: increment age by one month; retire at 65.
7. **Health/wellbeing**: prolonged unemployment degrades health, reducing future employability.

**Firm agents** execute:

1. **Observe demand**: calculate realized demand from consumer spending and I/O intermediate demand.
2. **Produce**: output is a function of labor, AI capital, and sector-specific productivity.
3. **Set prices**: adjust prices within bounds based on demand-capacity ratio.
4. **Calculate revenue and costs**: revenue from sales; costs from wages, intermediate inputs, and taxes.
5. **Hire or fire**: adjust workforce based on smoothed demand-capacity signals.
6. **Pay wages**: distribute payroll including seniority adjustments.

**Government agent** executes:

1. **Collect taxes**: income tax from persons, corporate tax from firms.
2. **Pay transfers**: unemployment benefits, UBI (if active), retraining subsidies.
3. **Adjust stabilizers**: modify tax rates and benefit levels based on economic conditions.
4. **Enforce budget constraint**: cap deficit spending; limit bailout exposure.

---

## 3. AI Shock Mechanism

### 3.1 S-Curve Adoption

AI adoption in each sector follows a logistic (S-curve) function:

```
adoption(t) = 1 / (1 + exp(-steepness * (t - midpoint)))
```

Each sector has a distinct midpoint (when 50% adoption is reached) and steepness parameter, reflecting empirical variation in automation timelines. Finance and retail adopt early and steeply; healthcare and government adopt later and more gradually.

### 3.2 Accelerating Capability Multiplier

AI capability compounds at 10% per year (approximately 0.83% per month), reflecting observed trends in AI performance benchmarks. This multiplier scales the effective labor displacement of AI capital, meaning that later-adopting sectors face a more capable technology when their adoption curves eventually rise. The compounding is applied to the AI productivity coefficient:

```
ai_capability(t) = base_capability * (1.10)^(t / 12)
```

### 3.3 Scenario Profiles

Four scenarios define the scope and intensity of AI displacement:

| Scenario | Sectors Affected | Displacement Range | AI Productivity Boost | Notes |
|---|---|---|---|---|
| **Partial** | Finance, Retail, Manufacturing | 20-50% | 1.5x | Knowledge workers only |
| **Full** | All 8 + new AI sector | 30-70% | 2x | Full labor capture, AI sector emerges |
| **Strong** | All 8 | 50-80% | 2x across all sectors | Accelerated timelines |
| **AGI** | All 8 | 80-95% | 3-5x | Near-total displacement |

In all scenarios, the accelerating capability multiplier compounds on top of the scenario-specific boost, making late-stage displacement significantly more severe than early-stage.

---

## 4. Feedback Loops

### 4.1 Engel's Law Demand Elasticity

Consumer spending follows Engel's law: as income falls, the share allocated to necessities (agriculture, healthcare) rises while discretionary spending (retail, finance) contracts disproportionately. This creates asymmetric demand shocks across sectors during displacement episodes.

### 4.2 Inequality Cascade

Rising inequality triggers a three-stage cascade:

1. **Rent transfer**: displaced workers lose wage income; firm profits (and AI capital returns) concentrate among owners. The Gini coefficient rises.
2. **Retraining gap**: displaced workers require retraining to enter new sectors, but retraining takes time (3-12 months) and success is not guaranteed. During this gap, they consume from savings and transfers.
3. **Confidence spiral**: when the Gini coefficient exceeds 0.40, consumer confidence decays at -1% per month. Reduced confidence suppresses discretionary spending, which reduces firm revenue, which triggers further layoffs.

### 4.3 Demand Destruction

When inequality-driven confidence erosion is sustained, aggregate demand contracts below the level needed to sustain current employment. This creates a self-reinforcing loop: demand destruction causes unemployment, unemployment worsens inequality, inequality further depresses demand.

### 4.4 I/O Multiplier Chains

Sectoral linkages amplify shocks through the input-output matrix. A contraction in manufacturing reduces intermediate demand for construction materials and financial services; a contraction in retail reduces demand for manufacturing output and agricultural products. These multiplier chains can convert a single-sector displacement event into an economy-wide recession.

---

## 5. Realism Mechanisms

### 5.1 Vacancy-Dependent Job Search

Unemployed persons do not find jobs at a fixed rate. The base job match rate is 30% per month, but this rate is modified by the ratio of vacancies to job seekers. When unemployment is high and vacancies are scarce, the effective match rate falls. This produces the empirically observed phenomenon of duration dependence: the longer aggregate unemployment persists, the harder it becomes for any individual to find work.

### 5.2 Hire/Fire Smoothing

Firms do not respond instantaneously to demand fluctuations. Hiring and firing decisions are based on a 3-month rolling average of the demand-to-capacity ratio:

| Decision | Threshold | Mechanism |
|---|---|---|
| Hire | Demand > 1.05x capacity (3-mo avg) | Post vacancy, attempt to fill |
| Fire | Demand < 0.85x capacity (3-mo avg) | Lay off lowest-seniority worker |

This smoothing prevents unrealistic churn and gives firms inertia consistent with real-world adjustment costs.

### 5.3 Seniority and Tenure Wages

Workers receive a base sectoral wage plus a seniority increment of +0.5% per year of tenure at the same firm. This creates wage dispersion within sectors and gives firms an incentive to retain experienced workers (who are more expensive to replace).

### 5.4 Government Budget Constraint

The government agent does not have unlimited fiscal capacity:

- **Deficit cap**: government spending cannot exceed revenue by more than a configurable percentage indefinitely.
- **Bailout limits**: the government can subsidize failing firms, but total bailout exposure is capped.
- **Firm failure**: firms that cannot cover costs for an extended period fail and are removed from the simulation; their workers are displaced.

### 5.5 Social Stability Index

Social stability is a composite index scored from 0 to 100, comprising four equally weighted components (25 points each):

| Component | Metric | Scoring |
|---|---|---|
| Unemployment rate | Current U-rate | 25 pts at 0%, 0 pts at 25%+ |
| Unemployment duration | Avg months unemployed | 25 pts at 0 mo, 0 pts at 12+ mo |
| Inequality trend | 3-mo change in Gini | 25 pts if stable/falling, 0 pts if rising fast |
| Real wage growth | YoY real wage change | 25 pts at +3%+, 0 pts at -5%+ decline |

The social stability index serves as a summary diagnostic and can trigger emergency policy responses when it falls below critical thresholds.

---

## 6. Calibration

### 6.1 Parameter Values

**Fiscal Parameters**

| Parameter | Value | Notes |
|---|---|---|
| Income tax rate | 25% baseline | Auto-stabilized range: 15-35% |
| Corporate tax rate | 15% | Plus 10% UBI surtax when UBI active |
| Unemployment benefit | 40% of avg wage | Duration: 6 months (extendable to 12) |
| UBI amount | $1,500/month | When activated as policy response |

**Labor Market Parameters**

| Parameter | Value |
|---|---|
| Base job match rate | 30%/month |
| Hiring threshold | Demand > 1.05x capacity (3-mo rolling avg) |
| Firing threshold | Demand < 0.85x capacity (3-mo rolling avg) |
| Seniority wage increment | +0.5%/year |
| Retirement age | 65 (replaced by 22-year-old) |

**Behavioral Parameters**

| Parameter | Value |
|---|---|
| Gini confidence penalty | -1%/month when Gini > 0.40 |
| GDP emergency brake | Freeze firing if GDP drops > 20% from peak |
| Price range | 0.5 - 2.0 (index) |
| Max price change | +/- 1%/month |

**AI Parameters**

| Parameter | Value |
|---|---|
| Capability growth rate | 10%/year (compounding) |
| Adoption function | Logistic (sector-specific midpoint and steepness) |

### 6.2 Baseline Verification

Before introducing AI shocks, the model is run for a burn-in period to verify baseline dynamics. The target steady state exhibits:

- **Unemployment rate**: approximately 5% (natural rate from frictional turnover and retirement replacement).
- **Gini coefficient**: 0.30-0.35 (moderate inequality from sectoral wage differentials and seniority).
- **GDP growth**: approximately 0% real (no exogenous productivity growth in baseline).
- **Government budget**: approximately balanced (tax revenue covers unemployment benefits with small surplus/deficit fluctuations).
- **Social stability index**: 80-90 (reflecting low unemployment and stable wages).

If baseline metrics deviate significantly from these targets, sector wages, firm counts, and matching parameters are adjusted until convergence.

---

## 7. AI Scenarios

### 7.1 Partial Automation

The partial scenario represents near-term AI deployment targeting knowledge-intensive tasks. Finance, retail, and manufacturing experience 20-50% labor displacement over 5-10 years. AI productivity boost is 1.5x. Healthcare, education, government, and construction are largely unaffected. This scenario tests whether displaced knowledge workers can be absorbed by less-affected sectors.

### 7.2 Full Automation

The full scenario extends displacement to all 8 sectors at 30-70% intensity, with a 2x productivity boost. A new AI sector emerges, employing a small number of highly paid workers who manage and maintain AI systems. This scenario tests whether the new sector and government transfers can offset broad displacement.

### 7.3 Strong AI

The strong scenario applies 2x productivity boosts uniformly across all sectors with accelerated adoption timelines, producing 50-80% displacement. The accelerating capability multiplier is particularly significant here, as late-adopting sectors face a much more capable technology. This scenario tests the limits of automatic stabilizers and conventional policy responses.

### 7.4 AGI

The AGI scenario represents near-total automation with 3-5x productivity boosts and 80-95% labor displacement across all sectors. This is a stress test rather than a forecast. It explores whether any combination of policy instruments can maintain social stability when human labor is almost entirely substituted.

In all scenarios, the accelerating capability multiplier (10%/year compounding) means that the effective displacement impact grows over time, even within a single scenario run. A sector reaching 50% adoption in year 5 faces a 1.61x capability multiplier; the same adoption level reached in year 10 faces a 2.59x multiplier.

---

## 8. Policy Responses

Six policy instruments are available, individually or in combination:

| Policy | Mechanism | Activation |
|---|---|---|
| **Automatic stabilizers** | Income tax rate adjusts within 15-35% band based on unemployment; benefit duration extends | Always active |
| **Extended benefits** | Unemployment benefits extended from 6 to 12 months | Triggered by sustained high unemployment |
| **Universal Basic Income** | $1,500/month to all persons regardless of employment | Configurable activation; funded by 10% corporate surtax |
| **Wealth tax** | Progressive tax on accumulated savings/capital | Configurable rate and threshold |
| **Employer of last resort** | Government hires unemployed persons at minimum wage for public works | Activated when unemployment exceeds threshold |
| **Retraining subsidies** | Government funds retraining programs; reduces sector-switching time | Activated alongside displacement events |

Policies interact in non-trivial ways. UBI funded by corporate surtax reduces firm profitability, potentially accelerating AI adoption (as firms seek to cut labor costs further). Employer-of-last-resort programs maintain demand but may crowd out private-sector recovery. These interaction effects are a primary object of study.

---

## 9. Known Limitations

This model makes significant simplifying assumptions that should be considered when interpreting results:

- **Small population (N=100)**: stochastic noise is high relative to signal. Results should be interpreted as distributions over many runs, not single trajectories. The small population also means that individual agent outcomes can disproportionately affect aggregate statistics.
- **Homogeneous firms within sectors**: all firms in a given sector have identical initial productivity and cost structures. Real-world firm heterogeneity (size, technology adoption, management quality) is not represented.
- **No credit or banking system**: there is no lending, borrowing, or interest rate mechanism. Firms finance operations from revenue and retained earnings only. This eliminates financial accelerator effects and credit crunches.
- **No housing market**: housing costs, rent, and property wealth are not modeled. In reality, housing is often the largest household expense and a major channel through which inequality affects welfare.
- **Simplified retraining**: retraining is modeled as a time delay with a probability of success. Real-world retraining involves institutional capacity, curriculum relevance, age discrimination, geographic mobility, and credential recognition.
- **No geographic dimension**: the economy is a single point in space. There is no commuting, migration, regional specialization, or spatial mismatch between vacancies and job seekers.
- **No international trade**: the economy is fully closed. There are no imports, exports, exchange rates, or foreign competition.
- **No technological creation of new sectors**: aside from the AI sector in the full-automation scenario, AI does not endogenously create new industries or job categories. Historically, technological revolutions have generated new sectors that partially absorbed displaced workers.

These limitations are accepted as the cost of tractability and interpretability. The model is designed to isolate specific causal mechanisms rather than to replicate the full complexity of a national economy.

---

## 10. Changelog

| Version | Date | Changes |
|---|---|---|
| 0.1 | 2026-03-14 | Initial model design: 100 persons, 20 firms, 8 sectors, 4 AI scenarios |
| | | Mesa ABM framework, S-curve adoption, I/O matrix |
| | | Six policy instruments, automatic stabilizers |
| | | Social stability index (4 components), GDP emergency brake |
| | | Vacancy-dependent job search, hire/fire smoothing |
| | | Accelerating AI capability multiplier (10%/yr compounding) |
