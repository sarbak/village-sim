"""Sector configuration, I/O matrix, and calibration constants."""

SECTORS = {
    "agriculture":    {"people": 8,  "firms": 1, "productivity": 3000, "base_wage": 2500},
    "manufacturing":  {"people": 12, "firms": 2, "productivity": 4500, "base_wage": 3200},
    "retail":         {"people": 22, "firms": 3, "productivity": 3500, "base_wage": 2800},
    "healthcare":     {"people": 10, "firms": 2, "productivity": 4000, "base_wage": 3200},
    "education":      {"people": 7,  "firms": 2, "productivity": 3200, "base_wage": 2600},
    "finance":        {"people": 6,  "firms": 2, "productivity": 3500, "base_wage": 3500},
    "information":    {"people": 8,  "firms": 2, "productivity": 4500, "base_wage": 4000},
    "government":     {"people": 15, "firms": 1, "productivity": 3500, "base_wage": 3000},
    "construction":   {"people": 12, "firms": 2, "productivity": 4000, "base_wage": 3000},
}
# Allocations calibrated so initial demand/capacity ≈ 1.0 for each sector.
# Finance/healthcare had 2x more workers than demand supported, causing
# immediate mass layoffs once grace period ended.

SECTOR_NAMES = list(SECTORS.keys())
TOTAL_PEOPLE = sum(s["people"] for s in SECTORS.values())  # 100
TOTAL_FIRMS = sum(s["firms"] for s in SECTORS.values())    # 20
INITIAL_UNEMPLOYED = 5
INITIAL_EMPLOYED = TOTAL_PEOPLE - INITIAL_UNEMPLOYED  # 95

# Input-output matrix: IO_MATRIX[consumer][supplier] = fraction of revenue spent
# Rows = consumer sector, Cols = supplier sector
IO_MATRIX = {
    "agriculture":   {"agriculture": 0,    "manufacturing": 0.05, "retail": 0.01, "healthcare": 0,    "education": 0,    "finance": 0.02, "information": 0.02, "government": 0.01, "construction": 0.01},
    "manufacturing": {"agriculture": 0.08, "manufacturing": 0.05, "retail": 0.02, "healthcare": 0,    "education": 0,    "finance": 0.03, "information": 0.04, "government": 0.01, "construction": 0.02},
    "retail":        {"agriculture": 0.04, "manufacturing": 0.08, "retail": 0.02, "healthcare": 0,    "education": 0,    "finance": 0.03, "information": 0.03, "government": 0.01, "construction": 0.01},
    "healthcare":    {"agriculture": 0.01, "manufacturing": 0.06, "retail": 0.02, "healthcare": 0.02, "education": 0.01, "finance": 0.04, "information": 0.04, "government": 0.01, "construction": 0.01},
    "education":     {"agriculture": 0,    "manufacturing": 0.02, "retail": 0.02, "healthcare": 0,    "education": 0.01, "finance": 0.03, "information": 0.03, "government": 0.02, "construction": 0.02},
    "finance":       {"agriculture": 0,    "manufacturing": 0.01, "retail": 0.02, "healthcare": 0,    "education": 0.01, "finance": 0.03, "information": 0.05, "government": 0.01, "construction": 0.01},
    "information":   {"agriculture": 0,    "manufacturing": 0.02, "retail": 0.01, "healthcare": 0,    "education": 0.01, "finance": 0.03, "information": 0.05, "government": 0.01, "construction": 0.01},
    "government":    {"agriculture": 0.01, "manufacturing": 0.04, "retail": 0.05, "healthcare": 0.02, "education": 0.04, "finance": 0.03, "information": 0.05, "government": 0,    "construction": 0.04},
    "construction":  {"agriculture": 0.01, "manufacturing": 0.12, "retail": 0.02, "healthcare": 0,    "education": 0,    "finance": 0.03, "information": 0.02, "government": 0.01, "construction": 0.02},
}

# Consumer spending weights across sectors (how people split their monthly spend)
CONSUMER_SPENDING_WEIGHTS = {
    "agriculture":   0.10,
    "manufacturing": 0.10,
    "retail":        0.28,
    "healthcare":    0.14,
    "education":     0.07,
    "finance":       0.08,
    "information":   0.08,
    "construction":  0.05,
    "government":    0.10,
}

# Income elasticity of demand (Engel's law)
# <1 = necessity (share shrinks as income rises), >1 = luxury (share grows)
INCOME_ELASTICITY = {
    "agriculture":   0.3,   # food is a necessity
    "manufacturing": 0.7,   # durable goods, moderate
    "retail":        0.9,   # near-unit elastic
    "healthcare":    1.3,   # spend more on health as income rises
    "education":     1.4,   # education is a luxury good
    "finance":       1.5,   # financial services scale with wealth
    "information":   1.6,   # tech/software scales with wealth
    "construction":  1.1,   # housing upgrades
    "government":    0.5,   # taxes/fees, not very elastic
}

# Tax rates
INCOME_TAX_RATE = 0.15
CORPORATE_TAX_RATE = 0.15
# Laissez-faire: minimal taxes, no active stabilizers
LF_INCOME_TAX_RATE = 0.05
LF_CORPORATE_TAX_RATE = 0.05

# UBI
UBI_AMOUNT = 500   # $/month per person (modest floor)
UBI_SURTAX = 0.05  # additional income tax to fund UBI
UBI_DEBT_CAP = 1_000_000  # max gov debt before UBI starts scaling down
GOV_SPENDING_FRACTION = 0.60  # fraction of tax revenue spent back into economy (rest covers baseline + reserves)
GOV_BASELINE_SPENDING_RATE = 0.03  # infrastructure/maintenance as fraction of GDP per month (~36% annualized)
GOV_MAX_DEFICIT_GDP_RATIO = 3.0   # max deficit as multiple of monthly GDP before austerity
UNEMPLOYMENT_BENEFIT_RATE = 0.40  # fraction of average wage (months 0-6)
UNEMPLOYMENT_BENEFIT_MONTHS = 6
UNEMPLOYMENT_BENEFIT_EXTENDED_MONTHS = 18  # extended duration (up from 12)
UNEMPLOYMENT_BENEFIT_RATE_EXTENDED = 0.30  # reduced rate for months 7-18

# Price constraints
PRICE_MIN = 0.5
PRICE_MAX = 2.0
PRICE_CHANGE_MAX = 0.01  # ±1% per month

# Hiring/firing thresholds
HIRE_THRESHOLD = 1.05  # demand > 1.05× capacity
FIRE_THRESHOLD = 0.85  # demand < 0.85× capacity

# Person constants
SAVINGS_INTEREST_RATE = 0.003  # 0.3% per month
SAVINGS_INVESTMENT_RATE = 0.03  # 3% of deposits recycled as firm investment per month
RETIREMENT_AGE = 65
NEW_WORKER_AGE = 22
DEBT_FLOOR = -1000
RETRAINING_SKILL_PENALTY = 0.70   # was 0.50 — calibrated to Heckman (15-25% wage loss, not 50%)
RETRAINING_RECOVERY_RATE = 0.06   # was 0.04 — recovery in ~5 months to baseline, not 12+
CONSUMPTION_SAVINGS_FRACTION = 0.05  # can spend up to 5% of savings
# Per-capita demand caps: sectors with natural consumption ceilings
# Caps total sector revenue (consumer + B2B) relative to population
# People can only eat so much food regardless of how rich the economy gets
SECTOR_DEMAND_CAP_PER_CAPITA = {
    "agriculture": 350,    # ~$350/mo food-chain revenue per capita
    "construction": 500,   # ~$500/mo housing/infrastructure per capita
}

# Sector distance: how hard it is to move between sectors
# Adjacent (distance 1) sectors share transferable skills
# Far (distance 2) sectors require completely different skill sets
# Job search weight = max(0.1, 1.0 - SECTOR_DISTANCE_PENALTY * distance)
_ADJACENT_SECTORS = {
    # Knowledge/office cluster
    frozenset(("information", "finance")): 1,
    frozenset(("finance", "education")): 1,
    frozenset(("information", "education")): 1,
    # Physical/hands-on cluster
    frozenset(("construction", "manufacturing")): 1,
    frozenset(("agriculture", "construction")): 1,
    frozenset(("agriculture", "manufacturing")): 1,
    # People-facing cluster
    frozenset(("healthcare", "education")): 1,
    frozenset(("retail", "healthcare")): 1,
    frozenset(("retail", "education")): 1,
    # Government is adjacent to all (generic admin/service skills)
    **{frozenset(("government", s)): 1 for s in SECTOR_NAMES if s != "government"},
}
SECTOR_DISTANCE_PENALTY = 0.30  # weight *= (1 - penalty * distance)


def get_sector_distance(a: str, b: str) -> int:
    """Return 0 (same), 1 (adjacent), or 2 (far) between two sectors."""
    if a == b:
        return 0
    return _ADJACENT_SECTORS.get(frozenset((a, b)), 2)

# Confidence
CONFIDENCE_MIN = 0.8
CONFIDENCE_MAX = 1.2
CONFIDENCE_MEAN_REVERSION = 0.10
CONFIDENCE_VOLATILITY = 0.01
GINI_CONFIDENCE_THRESHOLD = 0.40
GINI_CONFIDENCE_PENALTY = 0.01

# GDP emergency brake
GDP_DROP_THRESHOLD = 0.20

# Social stability
SOCIAL_STABILITY_LOW = 40
SOCIAL_STABILITY_CRITICAL = 25
PRODUCTIVITY_PENALTY_LOW = 0.05
PRODUCTIVITY_PENALTY_CRITICAL = 0.10

# AI automation — gradual S-curve adoption
# Each sector has: (max_productivity_boost, max_displacement, adoption_midpoint_months, adoption_steepness)
# midpoint = months after shock start when adoption hits 50%
# steepness = how sharp the S-curve is (higher = faster transition)
AI_SECTOR_PROFILES = {
    "partial": {
        "information": {"max_boost": 2.5, "max_displacement": 0.20, "midpoint": 8,  "steepness": 0.18},
        "finance":     {"max_boost": 1.8, "max_displacement": 0.30, "midpoint": 12, "steepness": 0.15},
        "education":   {"max_boost": 1.5, "max_displacement": 0.25, "midpoint": 18, "steepness": 0.12},
        "healthcare":  {"max_boost": 1.6, "max_displacement": 0.20, "midpoint": 24, "steepness": 0.10},
        "retail":      {"max_boost": 1.3, "max_displacement": 0.15, "midpoint": 30, "steepness": 0.08},
        "manufacturing": {"max_boost": 1.2, "max_displacement": 0.10, "midpoint": 36, "steepness": 0.08},
    },
    "full": {
        "information": {"max_boost": 3.0, "max_displacement": 0.15, "midpoint": 6,  "steepness": 0.20},
        "finance":     {"max_boost": 2.0, "max_displacement": 0.40, "midpoint": 10, "steepness": 0.18},
        "education":   {"max_boost": 1.7, "max_displacement": 0.35, "midpoint": 14, "steepness": 0.15},
        "healthcare":  {"max_boost": 1.8, "max_displacement": 0.30, "midpoint": 20, "steepness": 0.12},
        "retail":      {"max_boost": 1.5, "max_displacement": 0.25, "midpoint": 24, "steepness": 0.10},
        "manufacturing": {"max_boost": 1.4, "max_displacement": 0.20, "midpoint": 30, "steepness": 0.10},
    },
    "strong": {
        "information":   {"max_boost": 5.0, "max_displacement": 0.25, "midpoint": 4,  "steepness": 0.25},
        "finance":       {"max_boost": 3.0, "max_displacement": 0.60, "midpoint": 8,  "steepness": 0.22},
        "education":     {"max_boost": 2.5, "max_displacement": 0.50, "midpoint": 12, "steepness": 0.18},
        "healthcare":    {"max_boost": 2.8, "max_displacement": 0.45, "midpoint": 16, "steepness": 0.15},
        "retail":        {"max_boost": 2.2, "max_displacement": 0.40, "midpoint": 20, "steepness": 0.13},
        "manufacturing": {"max_boost": 2.0, "max_displacement": 0.35, "midpoint": 24, "steepness": 0.12},
        "construction":  {"max_boost": 1.8, "max_displacement": 0.30, "midpoint": 28, "steepness": 0.10},
        "agriculture":   {"max_boost": 1.6, "max_displacement": 0.25, "midpoint": 32, "steepness": 0.08},
        "government":    {"max_boost": 1.5, "max_displacement": 0.20, "midpoint": 36, "steepness": 0.08},
    },
    "agi": {
        "information":   {"max_boost": 8.0, "max_displacement": 0.50, "midpoint": 3,  "steepness": 0.30},
        "finance":       {"max_boost": 5.0, "max_displacement": 0.85, "midpoint": 6,  "steepness": 0.25},
        "education":     {"max_boost": 4.0, "max_displacement": 0.80, "midpoint": 8,  "steepness": 0.22},
        "healthcare":    {"max_boost": 4.5, "max_displacement": 0.75, "midpoint": 10, "steepness": 0.20},
        "retail":        {"max_boost": 3.5, "max_displacement": 0.80, "midpoint": 12, "steepness": 0.18},
        "manufacturing": {"max_boost": 4.0, "max_displacement": 0.85, "midpoint": 14, "steepness": 0.18},
        "construction":  {"max_boost": 3.0, "max_displacement": 0.70, "midpoint": 18, "steepness": 0.15},
        "agriculture":   {"max_boost": 3.5, "max_displacement": 0.75, "midpoint": 16, "steepness": 0.15},
        "government":    {"max_boost": 2.5, "max_displacement": 0.60, "midpoint": 24, "steepness": 0.12},
    },
}
AI_FULL_CAPTURE_RATE = 0.50  # fraction of information sector hiring AI captures in "full"
AI_CAPABILITY_GROWTH_RATE = 0.10  # 10% per year compounding capability growth
AI_CAPABILITY_CAP = 5.0  # max multiplier (prevents runaway productivity emptying sectors)

# Policy intervention thresholds
POLICY_UNEMPLOYMENT_TRIGGER = 0.12
POLICY_TRIGGER_MONTHS = 6
WEALTH_TAX_GINI_TRIGGER = 0.50

# Government employer-of-last-resort (aggressive hiring)
GOV_HIRE_TRIGGER = 0.08        # trigger at 8% unemployment (down from 10%)
GOV_HIRE_RATE = 0.15           # absorb 15% of unemployed/month (up from 10%)
GOV_HIRE_RESERVE_MONTHS = 3    # only need 3 months of wage reserves (down from 6)

# Infrastructure multiplier: gov workers boost these sectors' productivity
GOV_INFRASTRUCTURE_TARGETS = {
    "construction":  {"max_boost": 1.20, "sensitivity": 1.5},  # roads, permits
    "healthcare":    {"max_boost": 1.15, "sensitivity": 1.2},  # public health
    "education":     {"max_boost": 1.15, "sensitivity": 1.2},  # schools
    "agriculture":   {"max_boost": 1.10, "sensitivity": 1.0},  # extension services
    "manufacturing": {"max_boost": 1.05, "sensitivity": 0.8},  # regulation, standards
}
GOV_BASELINE_EMPLOYMENT = 15  # initial gov sector headcount
