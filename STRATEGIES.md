# Strategies for an AI-Disrupted Economy

Notes on what corporate and personal strategies the simulation's mechanics reward and punish. All claims below are grounded in the model's actual parameters and outputs, not general intuition.

---

## What the model tells us

Five scenarios, same 100-person economy, 20 years, seed 42:

| Scenario | Peak unemployment | Final unemployment | Final GDP vs baseline | Final Gini | Gov employees |
|----------|------------------:|-------------------:|----------------------:|-----------:|--------------:|
| Baseline | 10% | 8% | 1.0x | 0.20 | 10 |
| Partial | 44% | 16% | 1.4x | 0.54 | 28 |
| Full | 32% | 21% | 1.7x | 0.57 | 28 |
| Strong | 72% | 57% | 2.2x | 0.66 | 5 |
| AGI | 77% | 12% | 14.9x | 0.37 | 21 |

The paradox is visible: GDP grows while most people get poorer. The economy produces more with fewer workers. The surplus accrues to firms and the remaining employed. Gini explodes in the middle scenarios and only compresses in AGI where productivity is so extreme that the few remaining workers generate enough tax revenue and demand to pull unemployment back down.

---

## Personal strategies

### 1. Stay employed at all costs during the displacement wave

The model's single cruelest mechanic: switching sectors resets your skill to 0.50 (from 0.7-1.3), and it recovers at only 0.04/month. That's 12+ months to get back to baseline productivity. During that time you earn less (wage * skill), are first to be fired (firms fire lowest-skill), and are competing against established workers for jobs.

**Implication**: don't quit a stable job to chase a "hotter" sector. The retraining penalty is devastating. If you're in agriculture (displacement comes last, months 32+), stay put.

### 2. The safest sectors are the ones AI hits last

The S-curve adoption order determines when displacement arrives. In every scenario, the sequence is roughly:

1. Information (months 3-8) - hit first, hit hardest
2. Finance (months 6-12)
3. Education (months 12-18)
4. Healthcare (months 16-24)
5. Retail (months 20-30)
6. Manufacturing (months 24-36)
7. Construction (months 28+) - only hit in strong/AGI
8. Agriculture (months 32+) - only hit in strong/AGI
9. Government (months 36+) - only hit in AGI

But "safe" is relative. Agriculture and construction have low base wages ($2,500-3,000) and low income elasticity (0.3 and 1.1). They're stable but not lucrative.

### 3. Government employment is the true safety net

Government firms never fail (treasury-backed bailouts). Government workers can't be AI-displaced except in the AGI scenario, and even then it's the last sector hit (month 36, steepness 0.08 - barely registers in 20 years). In partial/full scenarios, gov employment nearly doubles from 15 to 28.

The tradeoff: government base wage is $3,000 vs $4,000 in information or $3,500 in finance. You earn less but you're essentially unfireable.

### 4. Savings are insurance, not investment

The model's savings mechanics:
- 0.3%/mo interest (3.7% annualized) - barely above zero
- 3% of deposits recycled as firm investment - you don't capture this return
- Debt floor at -$1,000 - hard bankruptcy
- Unemployed can spend 5% of savings/month on top of benefits

Savings buy you survival time. An unemployed person with $8,000 in savings can supplement expired benefits for over a year. A person with $500 hits the debt floor within months and loses consumption capacity, triggering a demand spiral for firms they used to buy from.

**Implication**: in a pre-shock economy, aggressively save. The propensity-to-consume mechanic (0.80-0.95) means poor people can't save effectively, creating a poverty trap.

### 5. Benefits have a cliff - act before month 18

Unemployment benefits: 40% of avg wage for 6 months, then 30% for months 7-18 (if extended), then zero. After month 18, your only income is savings drawdown. The model has no informal economy, no gig work, no charity. You're either employed or burning savings.

The 30% job search success rate * (1 - unemployment_rate) means at 50% unemployment, your monthly chance of finding a job is 15%. You need ~7 months of searching on average. Start before month 12.

### 6. Age matters more than skill

Workers retire at 65 and are replaced by a 22-year-old with skill 0.7 and $500-2,000 in savings. A 60-year-old in a disrupted sector faces: 5 years until forced retirement, skill reset to 0.5 on sector switch, low savings relative to remaining working years, and competition with 22-year-olds who have the same low skill but 40 more years of tenure ahead.

Young workers take the skill penalty too but recover over decades. Older workers might rationally choose government employment over retraining into a competitive sector.

---

## Corporate strategies

### 1. Hoard cash before the shock, spend during it

Firms need cash > wage * 3 to hire. Firms with negative cash for 12 months go bankrupt. The GDP emergency brake freezes firing when GDP drops 20% from peak, but it doesn't freeze the demand collapse.

Pre-shock: build cash reserves (6+ months of wage bill). The firms that survive the displacement wave emerge into a higher-productivity, lower-competition environment with the same demand base and fewer competitors.

### 2. Adopt AI early, but don't over-hire

The productivity boost applies to the whole firm, not per-worker. A firm with 3 workers at 3x productivity produces as much as a firm with 9 workers at base productivity, but with 1/3 the wage bill. The AI premium on wages (captured in quarterly adjustment) is only 7.5% of the productivity gain annually. Workers capture very little of the AI surplus.

**Implication**: adopt AI to boost productivity, let natural attrition shrink headcount, capture the margin. Don't hire aggressively into the AI boom - each new hire dilutes the productivity gain across a larger wage bill.

### 3. Sell necessities, not luxuries

Income elasticity determines which sectors collapse when wages fall:
- Agriculture (0.3) and government (0.5) hold steady - people always eat and pay taxes
- Retail (0.9) is near-unit elastic - stable
- Healthcare (1.3), education (1.4), finance (1.5), information (1.6) are luxuries - spending collapses with income

When mass unemployment hits, the luxury sectors lose demand from both displacement AND reduced spending by the remaining employed (Gini > 0.40 triggers demand destruction: `budget *= 1 - 0.5 * (gini - 0.40)`). At Gini 0.60, that's a 10% demand cut on top of everything else.

Agriculture and retail firms survive the shock period. Finance and information firms face a double squeeze: AI displaces their workers AND their remaining customers spend less on their services.

### 4. Become a government supplier

The I/O matrix shows government spends heavily on: information (0.05), retail (0.05), construction (0.04), education (0.04), manufacturing (0.04). Government procurement is baseline GDP * 3% + 60% of tax revenue, distributed through these weights.

As government employment grows (from 15 to 28 in partial/full scenarios), government B2B spending grows proportionally. Construction firms in particular benefit from both direct government procurement AND the infrastructure multiplier (+20% productivity boost at full gov staffing).

**Implication**: firms that can serve government contracts have a counter-cyclical revenue stream. When the private economy contracts, government spending expands.

### 5. Price stability is a survival mechanic

Prices can only move ±1%/month, capped at 0.5x-2.0x. Firms can't gouge during shortages or crash prices to compete. This means the winning strategy is volume, not margin. The firms that end up with the most employees capture the most B2B and consumer spending (distributed by headcount share).

In practice: don't fire too aggressively. The 6-month firing cooldown already prevents rapid downsizing, but firms that retain more workers capture more of the shrinking pie. The risk is cash depletion - but at max price (2.0x), revenue doubles, buying time.

### 6. The infrastructure multiplier creates a flywheel

Government hiring drives infrastructure. Infrastructure boosts construction (+20%), healthcare/education (+15%), agriculture (+10%), manufacturing (+5%). These sectors become more productive per worker, generating more revenue, paying more taxes, funding more government hiring.

This is the model's intended replacement for UBI: instead of cash transfers, government employment creates real output that makes the private economy more productive. Firms in infrastructure-boosted sectors should lean into this - their cost structure improves without any action on their part.

---

## Macro observations

### The "Strong" trap

The strong scenario is the worst outcome: 57% final unemployment, Gini 0.66, only 5 gov employees (treasury depleted). GDP is 2.2x baseline but concentrated among ~40 employed people. The government runs out of money to hire because tax revenue comes from a shrinking employed base while unemployment benefits drain the treasury.

This is the scenario where the economy gets rich but the people get poor. No personal or corporate strategy fully solves it - it's a coordination failure.

### AGI is paradoxically better

AGI displaces nearly everyone (77% peak unemployment) but productivity is so extreme (8x-14.9x) that the remaining workers generate massive revenue, taxes fund aggressive government hiring, and the economy rebuilds around a very different employment structure. Final unemployment drops to 12%, Gini compresses to 0.37. Retail and agriculture absorb workers because people still need to eat and shop, even in an AGI economy.

The strategic lesson: complete disruption is easier to recover from than partial disruption. The "Strong" scenario is the uncanny valley - enough displacement to break the social contract, not enough productivity to fund the repair.

### What's missing

The model doesn't have: entrepreneurship (no new firm creation), geographic mobility, informal economy, education as human capital investment, immigration/emigration, trade with other economies, political feedback loops, or AI-augmented workers (AI boosts firms, not individuals). These gaps mean the model likely overstates the severity of displacement and understates adaptation. But the core dynamics - demand destruction from unemployment, the retraining penalty, the government employment flywheel - are sound structural features that would operate in any economy with these feedback loops.
