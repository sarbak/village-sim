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
        # Wage variation: wider spread for realistic Gini (seniority, skill, role)
        self.wage_multiplier = self.model.random.lognormvariate(0, 0.35)
        self.wage = base_wage * self.wage_multiplier
        self.savings = self.model.random.uniform(500, 20000)
        self.age = age if age is not None else self.model.random.randint(22, 60)
        self.employer = None  # set during model init
        self.sector_skill = 1.0  # effective skill in current sector
        self.months_unemployed = 0
        self.income_this_month = 0
        self.consumption_this_month = 0
        self.health_penalty = 0  # accumulated health drag on productivity
        self.months_in_sector = 120  # assume established at start
        self.tenure_months = 120  # tenure at current employer
        self.retraining_bonus = 0  # government subsidy
        self.initial_sector = sector
        self.history = []  # populated each step

    @property
    def effective_productivity(self):
        base = self.sector_skill * (1.0 - self.health_penalty)
        return max(0.1, base)

    @property
    def propensity_to_consume(self):
        # Poor spend more (0.70-0.95 based on savings relative to avg)
        avg_savings = 5000
        ratio = self.savings / max(avg_savings, 1)
        return np.clip(0.95 - 0.25 * ratio, 0.70, 0.95)

    def step(self):
        self._receive_income()
        self._consume()
        self._save()
        self._job_search()
        self._health_update()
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
            "health": round(self.health_penalty, 2),
            "consumption": round(self.consumption_this_month, 0),
        })

    def _receive_income(self):
        gov = self.model.government
        if self.employed and self.employer:
            gross = self.wage * self.effective_productivity
            tax = gross * self.model.income_tax_rate
            gov.collect_income_tax(tax)
            net = gross - tax
            # UBI if active
            if gov.ubi_active:
                net += S.UBI_AMOUNT
            self.income_this_month = net
            self.months_unemployed = 0
        else:
            benefit = 0
            benefit_months = S.UNEMPLOYMENT_BENEFIT_MONTHS
            if gov.extended_benefits:
                benefit_months = 12
            if self.months_unemployed < benefit_months:
                avg_wage = self.model.avg_wage
                benefit = avg_wage * S.UNEMPLOYMENT_BENEFIT_RATE
            if gov.ubi_active:
                benefit += S.UBI_AMOUNT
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
        # Adjust base weights by income ratio: weight *= (income_ratio ^ (elasticity - 1))
        # Higher income → more on luxuries (elasticity > 1), less on necessities (< 1)
        avg_wage = max(1, self.model.avg_wage)
        income_ratio = max(0.2, self.income_this_month / avg_wage)  # clamp to avoid zeroes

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
            firms_in_sector = self.model.firms_by_sector.get(sector_name, [])
            if firms_in_sector:
                # Distribute proportionally by firm size (employee count)
                total_emp = sum(len(f.employees) for f in firms_in_sector)
                if total_emp > 0:
                    for firm in firms_in_sector:
                        share = len(firm.employees) / total_emp
                        firm.consumer_revenue += amount * share
                else:
                    # distribute equally if no employees
                    per_firm = amount / len(firms_in_sector)
                    for firm in firms_in_sector:
                        firm.consumer_revenue += per_firm

        self.savings -= self.consumption_this_month

    def _save(self):
        remaining = self.income_this_month - self.consumption_this_month
        self.savings += remaining
        # Interest on positive savings
        if self.savings > 0:
            self.savings *= (1 + S.SAVINGS_INTEREST_RATE)
        # Debt floor
        self.savings = max(self.savings, S.DEBT_FLOOR)

        # Rent transfer (inequality cascade): bottom 50% pay rent to top 20%
        if self.model.ai_scenario and self.model.post_shock_month > 0:
            sorted_people = sorted(self.model.people, key=lambda p: p.savings)
            n = len(sorted_people)
            bottom_half = sorted_people[:n // 2]
            if self in bottom_half:
                rent = self.model.avg_wage * S.RENT_FRACTION
                self.savings -= rent
                self.savings = max(self.savings, S.DEBT_FLOOR)
                # Rent goes to top 20%
                top_20 = sorted_people[int(n * 0.8):]
                if top_20:
                    per_person = rent / len(top_20)
                    for p in top_20:
                        p.savings += per_person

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

        # Prefer own sector (2x weight)
        weights = []
        for firm in available_jobs:
            w = 2.0 if firm.sector == self.sector else 1.0
            weights.append(w)

        chosen = self.model.random.choices(available_jobs, weights=weights, k=1)[0]

        # Switch sectors → retraining penalty
        if chosen.sector != self.sector:
            self.sector_skill = S.RETRAINING_SKILL_PENALTY
            self.months_in_sector = 0
            self.tenure_months = 0  # reset tenure on sector switch
            self.sector = chosen.sector
        else:
            self.tenure_months = 0  # reset tenure at new employer

        self.employed = True
        self.employer = chosen
        self.wage = chosen.wage * self.wage_multiplier
        chosen.employees.append(self)
        chosen.wants_to_hire = False

    def _health_update(self):
        if not self.model.ai_scenario or self.model.post_shock_month <= 0:
            return
        # Unemployed > 6 months: health penalty
        if not self.employed and self.months_unemployed > 6:
            self.health_penalty = min(0.5, self.health_penalty + S.HEALTH_PENALTY_UNEMPLOYED)
        # Bottom 20% income while employed: stress penalty
        elif self.employed:
            sorted_by_income = sorted(self.model.people, key=lambda p: p.income_this_month)
            n = len(sorted_by_income)
            bottom_20 = sorted_by_income[:n // 5]
            if self in bottom_20:
                self.health_penalty = min(0.3, self.health_penalty + S.HEALTH_PENALTY_LOW_INCOME)
        # Slow recovery when employed and not in bottom 20%
        if self.employed and self.health_penalty > 0:
            self.health_penalty = max(0, self.health_penalty - 0.005)

    def _age_step(self):
        self.age += 1 / 12  # monthly step
        # Tenure tracking
        if self.employed:
            self.tenure_months += 1
            # Tenure-based wage growth: +0.5% per year of tenure (~0.042%/month)
            if self.tenure_months % 12 == 0 and self.employer:
                self.wage *= 1.005
        # Retraining: skill recovery
        if self.sector_skill < 1.0:
            recovery = S.RETRAINING_RECOVERY_RATE + self.retraining_bonus
            # Wealth-based retraining speed (post-shock inequality cascade)
            if self.model.ai_scenario and self.model.post_shock_month > 0:
                sorted_by_savings = sorted(self.model.people, key=lambda p: p.savings)
                n = len(sorted_by_savings)
                top_30 = sorted_by_savings[int(n * 0.7):]
                if self in top_30:
                    recovery *= 2.0  # can afford better retraining
            self.sector_skill = min(1.0, self.sector_skill + recovery)

        if self.age >= S.RETIREMENT_AGE:
            self._retire()

    def _retire(self):
        if self.employed and self.employer:
            self.employer.employees.remove(self)
        # Replace with new worker
        self.age = S.NEW_WORKER_AGE
        self.savings = self.model.random.uniform(500, 2000)
        self.health_penalty = 0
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
        self.cash = self.wage * 10  # starting cash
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
        self.demand_bonus = 1.0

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
        self._demand_elasticity()
        self._small_firm_squeeze()
        self._annual_wage_adjustment()
        self._bailout_check()

    def _produce(self):
        avg_skill = 1.0
        if self.employees:
            avg_skill = np.mean([e.effective_productivity for e in self.employees])
        self.capacity = len(self.employees) * self.effective_productivity * avg_skill * self.price_level

    def _collect_revenue(self):
        # Demand noise
        noise = self.model.random.uniform(0.95, 1.05)
        self.total_revenue = (self.consumer_revenue + self.b2b_revenue) * noise * self.demand_bonus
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
            tax = profit * S.CORPORATE_TAX_RATE
            # AI surtax for UBI funding
            if self.model.government.ubi_active and self.ai_boosted:
                tax += profit * S.UBI_SURTAX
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
        elif smoothed_ratio < S.FIRE_THRESHOLD and len(self.employees) > 1 and self.model.month > 3:
            # Fire 1 person max (grace period for first 3 months)
            self._fire_one()

    def _fire_one(self):
        if not self.employees:
            return
        # Fire least skilled
        emp = min(self.employees, key=lambda e: e.sector_skill)
        emp.employed = False
        emp.employer = None
        self.employees.remove(emp)

    def _demand_elasticity(self):
        """Cheaper prices → more demand."""
        if len(self.revenue_history) >= 12:
            yoy_price_change = self.price_level - self.price_last_year
            if yoy_price_change < -0.05:
                self.demand_bonus = 1 + 0.3 * abs(yoy_price_change)
            else:
                self.demand_bonus = 1.0
        # Update yearly price tracking
        if self.model.month % 12 == 0:
            self.price_last_year = self.price_level

    def _small_firm_squeeze(self):
        """Post-shock: small firms lose share to AI-boosted competitors."""
        if not self.model.ai_scenario or self.model.post_shock_month <= 0:
            return
        sector_firms = self.model.firms_by_sector.get(self.sector, [])
        if len(sector_firms) < 2:
            return
        avg_prod = np.mean([f.productivity for f in sector_firms])
        if self.productivity < avg_prod * S.SMALL_FIRM_THRESHOLD:
            self.cash -= self.total_revenue * S.SMALL_FIRM_REVENUE_LOSS

    def _annual_wage_adjustment(self):
        if self.model.month % 12 != 0:
            return
        # Cost-of-living: match inflation
        inflation = self.model.inflation_rate
        adjustment = 1 + max(0, inflation)  # don't cut wages for deflation
        self.wage *= adjustment
        for emp in self.employees:
            emp.wage = self.wage * emp.wage_multiplier

    def _bailout_check(self):
        if self.cash < 0:
            self.months_negative_cash += 1
        else:
            self.months_negative_cash = 0

        if self.months_negative_cash >= 3:
            # Cap bailout at 2x sector wage bill
            sector_wage_bill = self.wage * max(1, len(self.employees))
            max_bailout = sector_wage_bill * 2
            bailout = min(abs(self.cash) + self.wage * 2, max_bailout)

            # Government budget constraint: only bail out if treasury allows
            gov = self.model.government
            if gov.treasury > bailout:
                self.cash += bailout
                gov.spend(bailout)
                self.months_negative_cash = 0
            elif self.months_negative_cash >= 6:
                # Firm fails: lay off all employees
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
        self.public_employees = []  # managed via government sector firms
        self.extended_benefits = False
        self.ubi_active = False
        self.wealth_tax_active = False
        self.high_unemployment_months = 0

    def collect_income_tax(self, amount):
        self.income_tax_collected += amount
        self.treasury += amount

    def collect_corporate_tax(self, amount):
        self.corporate_tax_collected += amount
        self.treasury += amount

    def pay_unemployment(self, amount):
        # Budget constraint: cap deficit spending
        if self.treasury < 0 and amount > self._monthly_tax_revenue() * 0.10:
            amount = max(0, self._monthly_tax_revenue() * 0.10)
        self.unemployment_spent += amount
        self.treasury -= amount

    def spend(self, amount):
        self.other_spending += amount
        self.treasury -= amount

    def _monthly_tax_revenue(self):
        return self.income_tax_collected + self.corporate_tax_collected

    def step(self):
        self._automatic_stabilizers()
        self._employer_of_last_resort()
        self._retraining_subsidies()
        self._policy_interventions()
        self._reset_monthly()

    def _automatic_stabilizers(self):
        unemp = self.model.unemployment_rate
        if unemp > 0.08:
            self.model.income_tax_rate = max(0.15, S.INCOME_TAX_RATE - 0.05)
        elif unemp < 0.03:
            self.model.income_tax_rate = min(0.35, S.INCOME_TAX_RATE + 0.05)
        else:
            # Gradually return to baseline
            current = self.model.income_tax_rate
            self.model.income_tax_rate += (S.INCOME_TAX_RATE - current) * 0.1

    def _employer_of_last_resort(self):
        if self.model.unemployment_rate <= 0.10:
            return
        # Direct hire into government firms
        gov_firms = self.model.firms_by_sector.get("government", [])
        if not gov_firms:
            return
        unemployed = [p for p in self.model.people if not p.employed]
        hired = 0
        for person in unemployed:
            if hired >= 2:  # max 2 per month
                break
            firm = self.model.random.choice(gov_firms)
            person.employed = True
            person.employer = firm
            person.sector = "government"
            person.wage = S.SECTORS["government"]["base_wage"] * person.wage_multiplier
            person.sector_skill = S.RETRAINING_SKILL_PENALTY
            person.months_in_sector = 0
            firm.employees.append(person)
            hired += 1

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

        # Phase 2: UBI
        if self.high_unemployment_months >= S.POLICY_TRIGGER_MONTHS * 2:
            self.ubi_active = True

        # Phase 3: Wealth tax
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
                tax = p.savings * 0.02  # 2% monthly wealth tax
                p.savings -= tax
                total_tax += tax
        # Redistribute as retraining grants
        unemployed = [p for p in self.model.people if not p.employed]
        if unemployed:
            per_person = total_tax / len(unemployed)
            for p in unemployed:
                p.savings += per_person

    def _reset_monthly(self):
        self.income_tax_collected = 0
        self.corporate_tax_collected = 0
        self.unemployment_spent = 0
        self.other_spending = 0
