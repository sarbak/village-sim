"""Person, Firm, and Government agents."""

import mesa
import numpy as np

from . import sectors as S


class Person(mesa.Agent):
    """Individual person in the village economy."""

    def __init__(self, model, sector=None, employed=True, age=None):
        super().__init__(model)
        self.sector = sector
        self.employed = employed
        base_wage = S.SECTORS[sector]["base_wage"] if sector else 0
        # Wage variation: moderate spread (seniority, skill, role)
        self.wage_multiplier = self.model.random.lognormvariate(0, 0.20)
        self.wage = base_wage * self.wage_multiplier
        self.savings = self.model.random.uniform(500, 8000)
        self.age = age if age is not None else self.model.random.randint(22, 60)
        self.employer = None  # set during model init
        # Skill varies by experience — established workers range 0.7-1.3
        self.sector_skill = self.model.random.uniform(0.7, 1.3)
        self.months_unemployed = 0
        self.income_this_month = 0
        self.consumption_this_month = 0
        self.months_in_sector = 120  # assume established at start
        self.tenure_months = 120  # tenure at current employer
        self.retraining_bonus = 0  # government subsidy
        self.initial_sector = sector
        self.history = []  # populated each step

    @property
    def effective_productivity(self):
        return max(0.1, self.sector_skill)

    @property
    def propensity_to_consume(self):
        # Poor spend more (0.80-0.95 based on savings relative to population avg)
        # Floor of 0.80 reflects that wealthier people spend on bigger things
        avg_savings = max(5000, self.model.avg_savings)
        ratio = self.savings / max(avg_savings, 1)
        return np.clip(0.95 - 0.15 * ratio, 0.80, 0.95)

    def step(self):
        self._receive_income()
        self._consume()
        self._save()
        self._job_search()
        self._age_step()
        self._record_history()

    def _record_history(self):
        self.history.append({
            "month": self.model.month,
            "age": round(self.age, 1),
            "sector": self.sector,
            "employed": self.employed,
            "wage": round(self.wage, 0),
            "income": round(self.income_this_month, 0),
            "savings": round(self.savings, 0),
            "skill": round(self.sector_skill, 2),
            "health": 0,
            "consumption": round(self.consumption_this_month, 0),
        })

    def _receive_income(self):
        gov = self.model.government
        if self.employed and self.employer:
            gross = self.wage * self.effective_productivity
            tax = gross * self.model.income_tax_rate
            gov.collect_income_tax(tax)
            net = gross - tax
            self.income_this_month = net
            self.months_unemployed = 0
        else:
            benefit = 0
            avg_wage = self.model.avg_wage
            if self.model.policy == "laissez_faire":
                # Laissez-faire: minimal 3-month benefits at reduced rate
                if self.months_unemployed < 3:
                    benefit = avg_wage * S.UNEMPLOYMENT_BENEFIT_RATE * 0.5
            else:
                if self.months_unemployed < S.UNEMPLOYMENT_BENEFIT_MONTHS:
                    # Months 0-6: full rate (40%)
                    benefit = avg_wage * S.UNEMPLOYMENT_BENEFIT_RATE
                elif gov.extended_benefits and self.months_unemployed < S.UNEMPLOYMENT_BENEFIT_EXTENDED_MONTHS:
                    # Months 7-18: reduced rate (30%) if extended benefits active
                    benefit = avg_wage * S.UNEMPLOYMENT_BENEFIT_RATE_EXTENDED
            # After benefits expire: no income (except UBI if active)
            self.income_this_month = benefit
            gov.pay_unemployment(benefit)
            self.months_unemployed += 1

    def _consume(self):
        budget = self.income_this_month * self.propensity_to_consume
        # Can also dip into savings
        savings_spend = max(0, self.savings * S.CONSUMPTION_SAVINGS_FRACTION)
        budget += savings_spend * (1 - self.propensity_to_consume)
        # Apply confidence multiplier
        budget *= self.model.confidence
        # Demand destruction at high inequality
        if self.model.gini > 0.40:
            budget *= 1 - 0.5 * (self.model.gini - 0.40)
        # Cap: can't spend more than income + 5% of savings
        max_spend = self.income_this_month + max(0, self.savings) * S.CONSUMPTION_SAVINGS_FRACTION
        budget = min(budget, max(0, max_spend))

        self.consumption_this_month = budget

        # Income-elastic spending weights (Engel's law)
        avg_wage = max(1, self.model.avg_wage)
        income_ratio = max(0.2, self.income_this_month / avg_wage)

        adjusted = {}
        for sector_name, base_weight in S.CONSUMER_SPENDING_WEIGHTS.items():
            elasticity = S.INCOME_ELASTICITY.get(sector_name, 1.0)
            adjusted[sector_name] = base_weight * (income_ratio ** (elasticity - 1))

        # Renormalize so weights sum to 1
        total_w = sum(adjusted.values())
        if total_w > 0:
            for k in adjusted:
                adjusted[k] /= total_w

        # Distribute spending across sectors
        for sector_name, weight in adjusted.items():
            amount = budget * weight
            amount = min(amount, S.SECTOR_DEMAND_CAP_PER_CAPITA.get(sector_name, amount))
            firms_in_sector = self.model.firms_by_sector.get(sector_name, [])
            if firms_in_sector:
                total_emp = sum(len(f.employees) for f in firms_in_sector)
                if total_emp > 0:
                    for firm in firms_in_sector:
                        share = len(firm.employees) / total_emp
                        firm.consumer_revenue += amount * share
                else:
                    per_firm = amount / len(firms_in_sector)
                    for firm in firms_in_sector:
                        firm.consumer_revenue += per_firm

        self.savings -= self.consumption_this_month

    def _save(self):
        # Income was not yet added; consumption was already subtracted in _consume()
        self.savings += self.income_this_month
        # Interest on positive savings
        if self.savings > 0:
            self.savings *= (1 + S.SAVINGS_INTEREST_RATE)
        # Debt floor
        self.savings = max(self.savings, S.DEBT_FLOOR)

    def _job_search(self):
        if self.employed:
            # Natural voluntary turnover: ~1% monthly chance of quitting
            if self.model.random.random() < 0.01:
                if self.employer:
                    self.employer.employees.remove(self)
                self.employed = False
                self.employer = None
            return

        # Job search success rate: 30% base, reduced by unemployment rate (fewer vacancies)
        if self.model.random.random() > 0.30 * (1 - self.model.unemployment_rate):
            return

        available_jobs = []
        for firm in self.model.firms:
            if firm.wants_to_hire and firm.cash > firm.wage * 3:
                available_jobs.append(firm)

        if not available_jobs:
            return

        # Prefer own sector (2x weight), penalize distant sectors
        weights = []
        for firm in available_jobs:
            if firm.sector == self.sector:
                w = 2.0
            else:
                dist = S.get_sector_distance(self.sector, firm.sector)
                w = max(0.1, 1.0 - S.SECTOR_DISTANCE_PENALTY * dist)
            weights.append(w)

        chosen = self.model.random.choices(available_jobs, weights=weights, k=1)[0]

        # Switch sectors -> retraining penalty
        if chosen.sector != self.sector:
            self.sector_skill = S.RETRAINING_SKILL_PENALTY
            self.months_in_sector = 0
            self.tenure_months = 0
            self.sector = chosen.sector
        else:
            self.tenure_months = 0

        self.employed = True
        self.employer = chosen
        self.wage = chosen.wage * self.wage_multiplier
        chosen.employees.append(self)
        chosen.wants_to_hire = False

    def _age_step(self):
        self.age += 1 / 12  # monthly step
        # Tenure tracking
        if self.employed:
            self.tenure_months += 1
            # Tenure-based wage growth: +0.5% per year of tenure
            if self.tenure_months % 12 == 0 and self.employer:
                self.wage *= 1.005
        # Retraining: skill recovery
        if self.sector_skill < 1.0:
            recovery = S.RETRAINING_RECOVERY_RATE + self.retraining_bonus
            self.sector_skill = min(1.0, self.sector_skill + recovery)

        if self.age >= S.RETIREMENT_AGE:
            self._retire()

    def _retire(self):
        if self.employed and self.employer:
            self.employer.employees.remove(self)
        # Replace with new worker
        self.age = S.NEW_WORKER_AGE
        self.savings = self.model.random.uniform(500, 2000)
        self.sector_skill = 0.7  # new worker, not fully skilled
        self.wage_multiplier = self.model.random.lognormvariate(0, 0.35)
        self.months_in_sector = 0
        self.tenure_months = 0
        self.months_unemployed = 0
        self.employed = False
        self.employer = None


class Firm(mesa.Agent):
    """A firm that produces goods/services and employs people."""

    def __init__(self, model, sector, firm_index=0):
        super().__init__(model)
        self.sector = sector
        self.firm_index = firm_index
        cfg = S.SECTORS[sector]
        self.base_productivity = cfg["productivity"]
        self.productivity = cfg["productivity"]
        self.wage = cfg["base_wage"]
        self.price_level = 1.0
        self.employees = []
        self.cash = cfg["base_wage"] * cfg["people"] // max(1, cfg["firms"]) * 6  # 6 months of wage bill
        self.consumer_revenue = 0
        self.b2b_revenue = 0
        self.total_revenue = 0
        self.demand = 0
        self.capacity = 0
        self.input_costs_paid = 0  # track for value-added GDP
        self.wants_to_hire = False
        self.wants_to_fire = False
        self.months_negative_cash = 0
        self.price_last_year = 1.0
        self.revenue_history = []
        self.demand_history = []  # 3-month rolling demand/capacity ratio
        self.ai_boosted = False
        self.infrastructure_boost = 1.0  # set by model from gov employment
        self.last_fire_month = -99  # cooldown: min 3 months between firings

    @property
    def effective_productivity(self):
        p = self.productivity
        # Social stability penalty
        si = self.model.social_stability_index
        if si < S.SOCIAL_STABILITY_CRITICAL:
            p *= (1 - S.PRODUCTIVITY_PENALTY_CRITICAL)
        elif si < S.SOCIAL_STABILITY_LOW:
            p *= (1 - S.PRODUCTIVITY_PENALTY_LOW)
        return p

    def step(self):
        self._produce()
        self._collect_revenue()
        self._pay_input_costs()
        self._pay_wages_and_tax()
        self._adjust_price()
        self._hiring_decisions()
        self._quarterly_wage_adjustment()
        self._bailout_check()

    def _produce(self):
        avg_skill = 1.0
        if self.employees:
            avg_skill = np.mean([e.effective_productivity for e in self.employees])
        self.capacity = len(self.employees) * self.effective_productivity * avg_skill * self.price_level * self.infrastructure_boost

    def _collect_revenue(self):
        # Demand noise
        noise = self.model.random.uniform(0.95, 1.05)
        self.total_revenue = (self.consumer_revenue + self.b2b_revenue) * noise
        # Per-capita demand cap: total sector revenue can't exceed cap * population
        cap = S.SECTOR_DEMAND_CAP_PER_CAPITA.get(self.sector)
        if cap is not None:
            max_revenue = cap * len(self.model.people)
            # Scale by this firm's share of sector employment
            sector_firms = self.model.firms_by_sector.get(self.sector, [self])
            total_sector_emp = sum(len(f.employees) for f in sector_firms) or 1
            firm_share = len(self.employees) / total_sector_emp
            self.total_revenue = min(self.total_revenue, max_revenue * firm_share)
        self.demand = self.total_revenue
        self.revenue_history.append(self.total_revenue)
        if len(self.revenue_history) > 12:
            self.revenue_history.pop(0)
        self.cash += self.total_revenue
        # Reset for next month
        self.consumer_revenue = 0
        self.b2b_revenue = 0

    def _pay_input_costs(self):
        """Pay supplier sectors per I/O matrix."""
        self.input_costs_paid = 0
        io_row = S.IO_MATRIX.get(self.sector, {})
        for supplier_sector, fraction in io_row.items():
            if fraction <= 0:
                continue
            cost = self.total_revenue * fraction
            # Adjust cost by supplier sector's price level
            supplier_firms = self.model.firms_by_sector.get(supplier_sector, [])
            if supplier_firms:
                avg_price = np.mean([f.price_level for f in supplier_firms])
                cost *= avg_price
                # Distribute payment to supplier firms by size
                total_emp = sum(len(f.employees) for f in supplier_firms)
                if total_emp > 0:
                    for sf in supplier_firms:
                        share = len(sf.employees) / total_emp
                        sf.b2b_revenue += cost * share
                else:
                    per_firm = cost / len(supplier_firms)
                    for sf in supplier_firms:
                        sf.b2b_revenue += per_firm
            self.cash -= cost
            self.input_costs_paid += cost

    def _pay_wages_and_tax(self):
        wage_bill = sum(e.wage * e.effective_productivity for e in self.employees)
        self.cash -= wage_bill
        # Corporate tax on profit
        profit = self.total_revenue - wage_bill
        if profit > 0:
            corp_rate = S.LF_CORPORATE_TAX_RATE if self.model.policy == "laissez_faire" else S.CORPORATE_TAX_RATE
            tax = profit * corp_rate
            self.model.government.collect_corporate_tax(tax)
            self.cash -= tax

    def _adjust_price(self):
        if self.capacity > 0:
            ratio = self.demand / self.capacity
        else:
            ratio = 1.0

        if ratio > 1.10:
            delta = min(S.PRICE_CHANGE_MAX, (ratio - 1.0) * 0.005)
        elif ratio < 0.85:
            delta = max(-S.PRICE_CHANGE_MAX, (ratio - 1.0) * 0.005)
        else:
            delta = 0

        self.price_level = np.clip(self.price_level + delta, S.PRICE_MIN, S.PRICE_MAX)

    def _hiring_decisions(self):
        self.wants_to_hire = False
        self.wants_to_fire = False

        # UBI and laissez-faire: government firms don't expand beyond initial headcount
        if self.model.policy in ("ubi", "laissez_faire") and self.sector == "government":
            initial = S.SECTORS["government"]["people"]
            if len(self.employees) >= initial:
                return

        if self.capacity <= 0:
            if self.cash > self.wage * 3:
                self.wants_to_hire = True
            return

        ratio = self.demand / self.capacity if self.capacity > 0 else 1.0

        # Track 3-month rolling average for smoothing
        self.demand_history.append(ratio)
        if len(self.demand_history) > 3:
            self.demand_history.pop(0)
        smoothed_ratio = sum(self.demand_history) / len(self.demand_history)

        # GDP emergency brake: freeze firing
        if self.model.gdp_emergency_brake:
            if smoothed_ratio > S.HIRE_THRESHOLD and self.cash > self.wage * 3:
                self.wants_to_hire = True
            return

        if smoothed_ratio > S.HIRE_THRESHOLD and self.cash > self.wage * 3:
            self.wants_to_hire = True
        elif smoothed_ratio < S.FIRE_THRESHOLD and len(self.employees) > 1:
            # Only fire if firm is losing money AND cooldown has elapsed (quarterly)
            if self.cash < self.wage * len(self.employees) * 3:
                if self.model.month - self.last_fire_month >= 6:
                    self._fire_one()
                    self.last_fire_month = self.model.month

    def _fire_one(self):
        if not self.employees:
            return
        # Fire least skilled
        emp = min(self.employees, key=lambda e: e.sector_skill)
        emp.employed = False
        emp.employer = None
        self.employees.remove(emp)

    def _quarterly_wage_adjustment(self):
        if self.model.month % 3 != 0:
            return
        # Quarterly cost-of-living: 1/4 of annual inflation adjustment
        inflation = self.model.inflation_rate
        if self.model.unemployment_rate > 0.10:
            # Phillips curve: high unemployment -> wage restraint
            quarterly = (1 + max(-0.02, inflation * 0.5)) ** 0.25 - 1
        else:
            quarterly = (1 + max(0, inflation)) ** 0.25 - 1

        adjustment = 1 + quarterly

        # AI productivity premium: workers in boosted sectors capture some gains
        if self.ai_boosted:
            prod_ratio = self.productivity / max(1, self.base_productivity)
            ai_premium = (prod_ratio - 1.0) * 0.30
            adjustment += max(0, ai_premium * 0.025)  # 1/4 of annual 10%

        self.wage *= adjustment
        for emp in self.employees:
            emp.wage = self.wage * emp.wage_multiplier

    def _bailout_check(self):
        # Government sector firms are tax-funded, never fail
        if self.sector == "government":
            if self.cash < 0:
                # Government covers its own operations from treasury
                shortfall = abs(self.cash) + self.wage
                gov = self.model.government
                self.cash += shortfall
                gov.other_spending += shortfall
                gov.treasury -= shortfall
            return

        if self.cash < 0:
            self.months_negative_cash += 1
        else:
            self.months_negative_cash = 0

        # Firm bankruptcy: if negative cash for 12 months, it fails
        if self.months_negative_cash >= 12 and self.employees:
            for emp in list(self.employees):
                emp.employed = False
                emp.employer = None
            self.employees.clear()
            self.cash = 0
            self.months_negative_cash = 0


class Government(mesa.Agent):
    """Government agent: taxation, spending, stabilizers."""

    def __init__(self, model):
        super().__init__(model)
        self.income_tax_collected = 0
        self.corporate_tax_collected = 0
        self.unemployment_spent = 0
        self.other_spending = 0
        self.treasury = 50000  # starting funds
        self.public_employees = []
        self.extended_benefits = False
        self.wealth_tax_active = False
        self.high_unemployment_months = 0
        # Monthly finance tracking
        self.bailout_spent = 0
        self.ubi_spent = 0
        self.hiring_spent = 0  # employer-of-last-resort wage costs
        self.infrastructure_spent = 0  # baseline infrastructure/procurement
        self.rebate_spent = 0  # laissez-faire tax rebates

    def collect_income_tax(self, amount):
        self.income_tax_collected += amount
        self.treasury += amount

    def collect_corporate_tax(self, amount):
        self.corporate_tax_collected += amount
        self.treasury += amount

    def pay_unemployment(self, amount):
        self.unemployment_spent += amount
        self.treasury -= amount

    def spend(self, amount):
        self.other_spending += amount
        self.treasury -= amount

    def step(self, finance_history: list | None = None):
        policy = self.model.policy
        if policy != "laissez_faire":
            self._automatic_stabilizers()
        self._government_spending()
        if policy == "gov_hiring":
            self._employer_of_last_resort()
        if policy == "ubi":
            self._pay_ubi()
        if policy == "laissez_faire":
            self._tax_rebate()
        else:
            self._retraining_subsidies()
            self._policy_interventions()
        # Snapshot after all spending/hiring, before counter reset
        if finance_history is not None:
            finance_history.append(self.get_monthly_snapshot())
        self._reset_monthly()

    def _automatic_stabilizers(self):
        unemp = self.model.unemployment_rate
        base_rate = S.INCOME_TAX_RATE
        if self.model.policy == "ubi":
            base_rate = S.INCOME_TAX_RATE + S.UBI_SURTAX
        if unemp > 0.08:
            self.model.income_tax_rate = max(base_rate, base_rate - 0.05)
        elif unemp < 0.03:
            self.model.income_tax_rate = min(0.35, base_rate + 0.05)
        else:
            current = self.model.income_tax_rate
            self.model.income_tax_rate += (base_rate - current) * 0.1

    def _employer_of_last_resort(self):
        if self.model.unemployment_rate <= S.GOV_HIRE_TRIGGER:
            return
        gov_firms = self.model.firms_by_sector.get("government", [])
        if not gov_firms:
            return
        gov_wage = S.SECTORS["government"]["base_wage"]
        unemployed = [p for p in self.model.people if not p.employed]
        # Aggressive hiring: absorb 15% of unemployed per month
        max_hires = max(1, int(len(unemployed) * S.GOV_HIRE_RATE))
        hired = 0
        for person in unemployed:
            if hired >= max_hires:
                break
            # Stop if treasury can't cover 3 months of this hire's wages
            if self.treasury < gov_wage * S.GOV_HIRE_RESERVE_MONTHS:
                break
            firm = self.model.random.choice(gov_firms)
            person.employed = True
            person.employer = firm
            person.sector = "government"
            person.wage = gov_wage * person.wage_multiplier
            person.sector_skill = S.RETRAINING_SKILL_PENALTY
            person.months_in_sector = 0
            firm.employees.append(person)
            self.hiring_spent += person.wage
            hired += 1

    def _pay_ubi(self):
        """Universal Basic Income: pay every person a flat monthly amount.

        Scales down linearly once treasury debt exceeds the cap ($1M):
        - At -$1M: 100% UBI
        - At -$1.5M: 0% UBI (fully paused until debt improves)
        """
        debt_cap = S.UBI_DEBT_CAP
        if self.treasury < -debt_cap:
            # Linear scale from 100% at -1M to 0% at -1.5M
            headroom = debt_cap * 0.5  # $500K phase-out window
            overshoot = -self.treasury - debt_cap
            scale = max(0.0, 1.0 - overshoot / headroom)
        else:
            scale = 1.0
        if scale <= 0:
            return
        amount = S.UBI_AMOUNT * scale
        total_ubi = amount * len(self.model.people)
        for person in self.model.people:
            person.savings += amount
            person.income_this_month += amount
        self.ubi_spent += total_ubi
        self.treasury -= total_ubi

    def _tax_rebate(self):
        """Laissez-faire: return excess treasury to citizens as tax rebates.

        When treasury exceeds 6 months of GDP, distribute the surplus
        equally to all citizens. This prevents unrealistic cash hoarding
        by the government in a low-tax, low-spend regime.
        """
        if self.model.gdp_history:
            threshold = self.model.gdp_history[-1] * 6  # 6 months of GDP
        else:
            threshold = 100000
        if self.treasury <= threshold:
            return
        surplus = self.treasury - threshold
        per_person = surplus / max(1, len(self.model.people))
        for person in self.model.people:
            person.savings += per_person
            person.income_this_month += per_person
        self.rebate_spent += surplus
        self.treasury -= surplus

    def _retraining_subsidies(self):
        if self.model.unemployment_rate <= 0.10:
            for p in self.model.people:
                p.retraining_bonus = 0
            return
        for p in self.model.people:
            if not p.employed and p.sector_skill < 1.0:
                p.retraining_bonus = 0.02
            else:
                p.retraining_bonus = 0

    def _policy_interventions(self):
        """Auto-triggered policies for AI shock scenarios."""
        if not self.model.ai_scenario:
            return

        unemp = self.model.unemployment_rate
        if unemp > S.POLICY_UNEMPLOYMENT_TRIGGER:
            self.high_unemployment_months += 1
        else:
            self.high_unemployment_months = max(0, self.high_unemployment_months - 1)

        # Phase 1: Extended benefits
        if self.high_unemployment_months >= S.POLICY_TRIGGER_MONTHS:
            self.extended_benefits = True

        # Phase 2: Wealth tax
        if self.model.gini > S.WEALTH_TAX_GINI_TRIGGER:
            self.wealth_tax_active = True
            self._apply_wealth_tax()

    def _apply_wealth_tax(self):
        sorted_people = sorted(self.model.people, key=lambda p: p.savings, reverse=True)
        n = len(sorted_people)
        top_10 = sorted_people[:n // 10]
        total_tax = 0
        for p in top_10:
            if p.savings > 0:
                tax = p.savings * 0.02
                p.savings -= tax
                total_tax += tax
        unemployed = [p for p in self.model.people if not p.employed]
        if unemployed:
            per_person = total_tax / len(unemployed)
            for p in unemployed:
                p.savings += per_person

    def _government_spending(self):
        """Government spends on public procurement and infrastructure.

        Two components:
        1. Baseline maintenance/infrastructure — fixed fraction of GDP,
           independent of tax revenue.  US federal+state spending is ~35%
           of GDP; we use a smaller share since our model only covers
           discretionary procurement, not transfer payments (those are
           handled separately as unemployment/UBI).
        2. Tax-revenue recycling — most of this month's tax intake is
           spent back into the private sector so the circular flow closes.
        """
        # 1. Baseline infrastructure/maintenance spending (~3% of GDP/month)
        if self.model.gdp_history:
            last_gdp = self.model.gdp_history[-1]
        else:
            last_gdp = sum(
                cfg["people"] * cfg["base_wage"]
                for cfg in S.SECTORS.values()
            )
        if self.model.policy == "laissez_faire":
            # Minimal government: only 1% baseline, 30% revenue recycling
            baseline_spend = last_gdp * 0.01
            monthly_rev = self.income_tax_collected + self.corporate_tax_collected
            revenue_spend = monthly_rev * 0.30
        else:
            baseline_spend = last_gdp * S.GOV_BASELINE_SPENDING_RATE
            # 2. Tax revenue recycling
            monthly_rev = self.income_tax_collected + self.corporate_tax_collected
            revenue_spend = monthly_rev * S.GOV_SPENDING_FRACTION

        spend_amount = baseline_spend + revenue_spend

        # Deficit ceiling: if treasury is deeply negative, scale back spending
        # Governments can deficit-spend but not without limit
        max_deficit = last_gdp * S.GOV_MAX_DEFICIT_GDP_RATIO
        if self.treasury < -max_deficit:
            # Austerity: only spend tax revenue, skip baseline
            spend_amount = revenue_spend * 0.5
        if spend_amount <= 0:
            return

        # Distribute using government's I/O row (infrastructure, education,
        # healthcare, construction, etc.)
        self._distribute_spending(spend_amount)
        self.treasury -= spend_amount
        self.infrastructure_spent += spend_amount
        self.other_spending += spend_amount

    def _distribute_spending(self, amount):
        """Distribute government spending to sectors via I/O weights."""
        io_row = S.IO_MATRIX.get("government", {})
        total_weight = sum(io_row.values())
        if total_weight <= 0:
            per_firm = amount / max(1, len(self.model.firms))
            for firm in self.model.firms:
                firm.b2b_revenue += per_firm
        else:
            for sector, fraction in io_row.items():
                if fraction <= 0:
                    continue
                sector_spend = amount * (fraction / total_weight)
                supplier_firms = self.model.firms_by_sector.get(sector, [])
                if supplier_firms:
                    total_emp = sum(len(f.employees) for f in supplier_firms)
                    if total_emp > 0:
                        for sf in supplier_firms:
                            share = len(sf.employees) / total_emp
                            sf.b2b_revenue += sector_spend * share
                    else:
                        per_firm = sector_spend / len(supplier_firms)
                        for sf in supplier_firms:
                            sf.b2b_revenue += per_firm

    def get_monthly_snapshot(self):
        """Return this month's government finance data."""
        revenue = self.income_tax_collected + self.corporate_tax_collected
        spending = self.unemployment_spent + self.bailout_spent + self.other_spending + self.ubi_spent + self.rebate_spent
        return {
            "revenue": round(float(revenue), 2),
            "income_tax": round(float(self.income_tax_collected), 2),
            "corporate_tax": round(float(self.corporate_tax_collected), 2),
            "spending": round(float(spending), 2),
            "unemployment": round(float(self.unemployment_spent), 2),
            "ubi": round(float(self.ubi_spent), 2),
            "rebate": round(float(self.rebate_spent), 2),
            "hiring": round(float(self.hiring_spent), 2),
            "infrastructure": round(float(self.infrastructure_spent), 2),
            "bailouts": round(float(self.bailout_spent), 2),
            "other": round(float(self.other_spending), 2),
            "treasury": round(float(self.treasury), 2),
            "deficit": round(float(spending - revenue), 2),
        }

    def _reset_monthly(self):
        self.income_tax_collected = 0
        self.corporate_tax_collected = 0
        self.unemployment_spent = 0
        self.bailout_spent = 0
        self.ubi_spent = 0
        self.hiring_spent = 0
        self.infrastructure_spent = 0
        self.rebate_spent = 0
        self.other_spending = 0
