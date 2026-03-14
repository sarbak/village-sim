"""Sector configuration, I/O matrix, and calibration constants."""

SECTORS = {
    "agriculture":    {"people": 2,  "firms": 1, "productivity": 3000, "base_wage": 4000},
    "manufacturing":  {"people": 10, "firms": 2, "productivity": 4500, "base_wage": 5200},
    "retail":         {"people": 30, "firms": 6, "productivity": 3500, "base_wage": 4200},
    "healthcare":     {"people": 13, "firms": 3, "productivity": 5000, "base_wage": 5800},
    "education":      {"people": 9,  "firms": 2, "productivity": 4000, "base_wage": 4500},
    "finance":        {"people": 15, "firms": 3, "productivity": 6000, "base_wage": 6500},
    "government":     {"people": 15, "firms": 1, "productivity": 3500, "base_wage": 5000},
    "construction":   {"people": 6,  "firms": 2, "productivity": 5000, "base_wage": 5500},
}

SECTOR_NAMES = list(SECTORS.keys())
TOTAL_PEOPLE = sum(s["people"] for s in SECTORS.values())  # 100
TOTAL_FIRMS = sum(s["firms"] for s in SECTORS.values())    # 20
INITIAL_UNEMPLOYED = 5
INITIAL_EMPLOYED = TOTAL_PEOPLE - INITIAL_UNEMPLOYED  # 95

# Input-output matrix: IO_MATRIX[consumer][supplier] = fraction of revenue spent
# Rows = consumer sector, Cols = supplier sector
IO_MATRIX = {
    "agriculture":   {"agriculture": 0,    "manufacturing": 0.10, "retail": 0.02, "healthcare": 0,    "education": 0,    "finance": 0.05, "government": 0.02, "construction": 0.03},
    "manufacturing": {"agriculture": 0.15, "manufacturing": 0.10, "retail": 0.03, "healthcare": 0,    "education": 0,    "finance": 0.08, "government": 0.02, "construction": 0.05},
    "retail":        {"agriculture": 0.08, "manufacturing": 0.15, "retail": 0.05, "healthcare": 0,    "education": 0,    "finance": 0.08, "government": 0.02, "construction": 0.02},
    "healthcare":    {"agriculture": 0.02, "manufacturing": 0.12, "retail": 0.05, "healthcare": 0.05, "education": 0.03, "finance": 0.10, "government": 0.03, "construction": 0.02},
    "education":     {"agriculture": 0,    "manufacturing": 0.05, "retail": 0.03, "healthcare": 0,    "education": 0.03, "finance": 0.06, "government": 0.05, "construction": 0.03},
    "finance":       {"agriculture": 0.01, "manufacturing": 0.03, "retail": 0.05, "healthcare": 0,    "education": 0.02, "finance": 0.08, "government": 0.03, "construction": 0.02},
    "government":    {"agriculture": 0.02, "manufacturing": 0.08, "retail": 0.10, "healthcare": 0.05, "education": 0.08, "finance": 0.08, "government": 0,    "construction": 0.08},
    "construction":  {"agriculture": 0.03, "manufacturing": 0.25, "retail": 0.03, "healthcare": 0,    "education": 0,    "finance": 0.06, "government": 0.03, "construction": 0.05},
}

# Consumer spending weights across sectors (how people split their monthly spend)
CONSUMER_SPENDING_WEIGHTS = {
    "agriculture":   0.10,
    "manufacturing": 0.12,
    "retail":        0.30,
    "healthcare":    0.15,
    "education":     0.08,
    "finance":       0.10,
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
    "construction":  1.1,   # housing upgrades
    "government":    0.5,   # taxes/fees, not very elastic
    "ai_tech":       1.6,   # early adopters are wealthier
}

# Tax rates
INCOME_TAX_RATE = 0.25
CORPORATE_TAX_RATE = 0.15
UNEMPLOYMENT_BENEFIT_RATE = 0.40  # fraction of average wage
UNEMPLOYMENT_BENEFIT_MONTHS = 6

# Price constraints
PRICE_MIN = 0.5
PRICE_MAX = 2.0
PRICE_CHANGE_MAX = 0.01  # ±1% per month

# Hiring/firing thresholds
HIRE_THRESHOLD = 1.05  # demand > 1.05× capacity
FIRE_THRESHOLD = 0.85  # demand < 0.85× capacity

# Person constants
SAVINGS_INTEREST_RATE = 0.003  # 0.3% per month
RETIREMENT_AGE = 65
NEW_WORKER_AGE = 22
DEBT_FLOOR = -1000
RETRAINING_SKILL_PENALTY = 0.5
RETRAINING_RECOVERY_RATE = 0.04  # per month
CONSUMPTION_SAVINGS_FRACTION = 0.05  # can spend up to 5% of savings

# Confidence
CONFIDENCE_MIN = 0.8
CONFIDENCE_MAX = 1.2
CONFIDENCE_MEAN_REVERSION = 0.05
CONFIDENCE_VOLATILITY = 0.02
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
        "finance":    {"max_boost": 1.8, "max_displacement": 0.30, "midpoint": 12, "steepness": 0.15},
        "education":  {"max_boost": 1.5, "max_displacement": 0.25, "midpoint": 18, "steepness": 0.12},
        "healthcare": {"max_boost": 1.6, "max_displacement": 0.20, "midpoint": 24, "steepness": 0.10},
        "retail":     {"max_boost": 1.3, "max_displacement": 0.15, "midpoint": 30, "steepness": 0.08},
        "manufacturing": {"max_boost": 1.2, "max_displacement": 0.10, "midpoint": 36, "steepness": 0.08},
    },
    "full": {
        "finance":    {"max_boost": 2.0, "max_displacement": 0.40, "midpoint": 10, "steepness": 0.18},
        "education":  {"max_boost": 1.7, "max_displacement": 0.35, "midpoint": 14, "steepness": 0.15},
        "healthcare": {"max_boost": 1.8, "max_displacement": 0.30, "midpoint": 20, "steepness": 0.12},
        "retail":     {"max_boost": 1.5, "max_displacement": 0.25, "midpoint": 24, "steepness": 0.10},
        "manufacturing": {"max_boost": 1.4, "max_displacement": 0.20, "midpoint": 30, "steepness": 0.10},
    },
    "strong": {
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
AI_NEW_SECTOR_MONTH = 18  # months after shock start when AI/Tech sector spawns
AI_FULL_CAPTURE_RATE = 0.50  # fraction of new sector jobs AI captures in "full"
AI_CAPABILITY_GROWTH_RATE = 0.10  # 10% per year compounding capability growth

# Inequality cascade thresholds
RENT_FRACTION = 0.05  # of avg wage, paid by bottom 50%
HEALTH_PENALTY_UNEMPLOYED = 0.02  # per month after 6 months
HEALTH_PENALTY_LOW_INCOME = 0.01
SMALL_FIRM_THRESHOLD = 0.6  # below 0.6× sector avg productivity → losing share
SMALL_FIRM_REVENUE_LOSS = 0.05

# Policy intervention thresholds
POLICY_UNEMPLOYMENT_TRIGGER = 0.12
POLICY_TRIGGER_MONTHS = 6
UBI_AMOUNT = 1500
UBI_SURTAX = 0.10
WEALTH_TAX_GINI_TRIGGER = 0.50
