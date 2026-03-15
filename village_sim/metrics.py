"""Metric computation functions for the village economy."""

import numpy as np


def compute_gdp(model):
    """GDP = sum of firm value-added (revenue - input costs) + government spending."""
    value_added = sum(f.total_revenue - f.input_costs_paid for f in model.firms)
    gov_spend = model.government.unemployment_spent + model.government.other_spending
    # Add public employee wages
    gov_firms = model.firms_by_sector.get("government", [])
    for gf in gov_firms:
        gov_spend += sum(e.wage * e.effective_productivity for e in gf.employees)
    return value_added + gov_spend


def compute_unemployment_rate(model):
    """Fraction of population that is unemployed."""
    unemployed = sum(1 for p in model.people if not p.employed)
    return unemployed / len(model.people)


def compute_inflation(model):
    """YoY price index change (average across all firms)."""
    if model.month < 12:
        return 0.0
    current_prices = np.mean([f.price_level for f in model.firms])
    # Compare to stored price index
    if len(model.price_index_history) >= 12:
        old_price = model.price_index_history[-12]
        if old_price > 0:
            return (current_prices - old_price) / old_price
    return 0.0


def compute_gini(model):
    """Gini coefficient of income distribution."""
    incomes = sorted([p.income_this_month for p in model.people])
    n = len(incomes)
    if n == 0 or sum(incomes) == 0:
        return 0.0
    # Shift incomes to be non-negative for Gini calculation
    min_inc = min(incomes)
    if min_inc < 0:
        incomes = [i - min_inc for i in incomes]
    total = sum(incomes)
    if total == 0:
        return 0.0
    cumulative = 0
    gini_sum = 0
    for i, inc in enumerate(incomes):
        cumulative += inc
        gini_sum += cumulative
    gini = 1 - 2 * gini_sum / (n * total) + 1 / n
    return np.clip(gini, 0, 1)


def compute_avg_wage(model):
    """Average income across ALL people (employed wages + UBI + benefits).

    This gives a more realistic picture of purchasing power than
    just averaging employed wages.
    """
    if not model.people:
        return 0
    return np.mean([p.income_this_month for p in model.people])


def compute_avg_wage_by_sector(model):
    """Average wage per sector."""
    wages = {}
    for sector in model.firms_by_sector:
        employed_in_sector = [p for p in model.people if p.employed and p.sector == sector]
        if employed_in_sector:
            wages[sector] = np.mean([p.wage for p in employed_in_sector])
        else:
            wages[sector] = 0
    return wages


def compute_sector_employment(model):
    """Employment count per sector."""
    emp = {}
    for sector in model.firms_by_sector:
        emp[sector] = sum(1 for p in model.people if p.employed and p.sector == sector)
    return emp


def compute_sector_productivity(model):
    """Average productivity per sector."""
    prod = {}
    for sector, firms in model.firms_by_sector.items():
        if firms:
            prod[sector] = np.mean([f.productivity for f in firms])
        else:
            prod[sector] = 0
    return prod


def compute_savings_rate(model):
    """Average savings as fraction of income."""
    total_income = sum(p.income_this_month for p in model.people)
    total_consumption = sum(p.consumption_this_month for p in model.people)
    if total_income <= 0:
        return 0
    return (total_income - total_consumption) / total_income


def compute_sector_output(model):
    """Revenue by sector."""
    output = {}
    for sector, firms in model.firms_by_sector.items():
        output[sector] = sum(f.total_revenue for f in firms)
    return output


def compute_consumer_spending(model):
    """Total household consumption spending."""
    return sum(p.consumption_this_month for p in model.people)


def compute_b2b_volume(model):
    """Total inter-industry transaction volume."""
    return sum(f.b2b_revenue for f in model.firms)


def compute_social_stability(model):
    """
    Composite index 0-100 based on:
    - Unemployment rate (current level)
    - Unemployment duration (avg months unemployed)
    - Inequality trend (Gini change over last 12 months)
    - Real wage growth (wage growth - inflation)
    """
    unemp_rate = model.unemployment_rate

    # Unemployment rate component (0-25)
    # 0% → 25, 20%+ → 0
    unemp_rate_score = max(0, 25 * (1 - unemp_rate / 0.20))

    # Unemployment duration component (0-25)
    unemployed = [p for p in model.people if not p.employed]
    if unemployed:
        avg_duration = np.mean([p.months_unemployed for p in unemployed])
    else:
        avg_duration = 0
    # 0 months → 25, 12+ months → 0
    unemp_duration_score = max(0, 25 * (1 - avg_duration / 12))

    # Inequality trend (0-25)
    if len(model.gini_history) >= 12:
        gini_change = model.gini_history[-1] - model.gini_history[-12]
    elif len(model.gini_history) >= 2:
        gini_change = model.gini_history[-1] - model.gini_history[0]
    else:
        gini_change = 0
    # Falling or stable Gini → 25, rising by 0.1+ → 0
    ineq_score = max(0, 25 * (1 - gini_change / 0.1))

    # Real wage growth (0-25)
    if model.month >= 12 and len(model.wage_history) >= 12:
        wage_growth = (model.wage_history[-1] - model.wage_history[-12]) / max(model.wage_history[-12], 1)
        real_growth = wage_growth - model.inflation_rate
    else:
        real_growth = 0
    # +2% → 25, -5%+ → 0
    wage_score = max(0, min(25, 25 * (real_growth + 0.05) / 0.07))

    return np.clip(unemp_rate_score + unemp_duration_score + ineq_score + wage_score, 0, 100)


# Consumer basket: monthly cost of a standard set of goods/services
# Based on consumer spending weights × average sector price × base amount
# A "basket" represents the minimum monthly spend for a household
BASKET_COMPOSITION = {
    "agriculture": 300,    # food
    "manufacturing": 200,  # clothing, household goods
    "retail": 400,         # general shopping
    "healthcare": 250,     # medical + insurance
    "education": 100,      # supplies, fees
    "finance": 100,        # banking, insurance
    "information": 150,    # phone, internet, software
    "construction": 100,   # rent/maintenance proxy
    "government": 50,      # fees, taxes, licenses
}
BASKET_BASE_COST = sum(BASKET_COMPOSITION.values())  # $1,650/month


def compute_basket_cost(model):
    """Current cost of the consumer basket adjusted for sector price levels."""
    cost = 0
    for sector, base_amount in BASKET_COMPOSITION.items():
        firms = model.firms_by_sector.get(sector, [])
        if firms:
            avg_price = np.mean([f.price_level for f in firms])
        else:
            avg_price = 1.0
        cost += base_amount * avg_price
    return cost


def compute_basket_affordability(model):
    """How many baskets each income quartile can afford per month.

    Returns dict with keys: q1, q2, q3, q4 (bottom to top quartile),
    each value = number of baskets affordable from monthly income.
    Also includes basket_cost (current cost of one basket).
    """
    basket_cost = compute_basket_cost(model)
    if basket_cost <= 0:
        return {"q1": 0, "q2": 0, "q3": 0, "q4": 0, "basket_cost": 0}

    # Use total monthly income (wage + benefits + UBI + savings drawdown)
    incomes = sorted([p.income_this_month for p in model.people])
    n = len(incomes)
    if n == 0:
        return {"q1": 0, "q2": 0, "q3": 0, "q4": 0, "basket_cost": basket_cost}

    q_size = n // 4
    quartiles = {
        "q1": incomes[:q_size],
        "q2": incomes[q_size:2*q_size],
        "q3": incomes[2*q_size:3*q_size],
        "q4": incomes[3*q_size:],
    }

    result = {"basket_cost": round(float(basket_cost), 2)}
    for q_name, q_incomes in quartiles.items():
        avg_income = float(np.mean(q_incomes)) if q_incomes else 0.0
        result[q_name] = round(avg_income / basket_cost, 2)

    return result
