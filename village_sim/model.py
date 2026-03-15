"""VillageEconomy Mesa Model — step orchestration and AI shock."""

import mesa
import numpy as np

from . import sectors as S
from .agents import Person, Firm, Government
from . import metrics


class VillageEconomy(mesa.Model):
    """Agent-based village economy simulation."""

    def __init__(self, seed=None, ai_shock_year=None, ai_scenario=None, policy="gov_hiring"):
        super().__init__(seed=seed)
        self.month = 0
        self.policy = policy  # "gov_hiring" | "ubi" | "laissez_faire"
        # Set tax rates based on policy
        if policy == "laissez_faire":
            self.income_tax_rate = S.LF_INCOME_TAX_RATE
        elif policy == "ubi":
            self.income_tax_rate = S.INCOME_TAX_RATE + S.UBI_SURTAX
        else:
            self.income_tax_rate = S.INCOME_TAX_RATE
        self.confidence = 1.0

        # AI shock config
        self.ai_shock_year = ai_shock_year
        self.ai_scenario = ai_scenario
        self.ai_shock_applied = False
        self.post_shock_month = 0
        self.ai_capability_multiplier = 1.0  # grows over time, accelerating AI impact

        # Tracking
        self.gdp_history = []
        self.unemployment_history = []
        self.inflation_history = []
        self.gini_history = []
        self.wage_history = []
        self.price_index_history = []
        self.social_stability_history = []
        self.b2b_volume_history = []
        self.sector_output_history = []
        self.sector_employment_history = []
        self.sector_productivity_history = []
        self.sector_wage_history = []
        self.savings_rate_history = []
        self.confidence_history = []
        self.gov_finance_history = []
        self.ai_adoption_history = []
        self.basket_affordability_history = []
        self.consumer_spending_history = []
        self.gdp_peak = 0
        self.gdp_emergency_brake = False

        # Create agents
        self._create_agents()

        # Initial metrics
        self.avg_wage = metrics.compute_avg_wage(self)
        self.avg_savings = np.mean([p.savings for p in self.people]) if self.people else 5000
        self.unemployment_rate = S.INITIAL_UNEMPLOYED / S.TOTAL_PEOPLE
        self.inflation_rate = 0
        self.gini = 0.30
        self.social_stability_index = 80

    def _create_agents(self):
        """Initialize all persons, firms, and government."""
        self.people = []
        self.firms = []
        self.firms_by_sector = {}

        # Create firms
        for sector_name, cfg in S.SECTORS.items():
            sector_firms = []
            for i in range(cfg["firms"]):
                firm = Firm(self, sector_name, firm_index=i)
                sector_firms.append(firm)
                self.firms.append(firm)
            self.firms_by_sector[sector_name] = sector_firms

        # Create people and assign to firms
        people_to_create = []
        for sector_name, cfg in S.SECTORS.items():
            for _ in range(cfg["people"]):
                people_to_create.append(sector_name)

        # Shuffle and designate some as unemployed
        self.random.shuffle(people_to_create)
        unemployed_indices = set(self.random.sample(range(len(people_to_create)), S.INITIAL_UNEMPLOYED))

        for idx, sector_name in enumerate(people_to_create):
            employed = idx not in unemployed_indices
            person = Person(self, sector=sector_name, employed=employed)
            self.people.append(person)

            if employed:
                # Assign to a firm in the sector
                sector_firms = self.firms_by_sector[sector_name]
                # Round-robin assignment
                firm = min(sector_firms, key=lambda f: len(f.employees))
                person.employer = firm
                person.wage = firm.wage
                firm.employees.append(person)

        # Create government
        self.government = Government(self)

    @property
    def avg_wage(self):
        return self._avg_wage

    @avg_wage.setter
    def avg_wage(self, value):
        self._avg_wage = value

    def step(self):
        """Execute one month of simulation."""
        self.month += 1

        # Update confidence (mean-reverting random walk)
        self._update_confidence()

        # 1. Recycle savings as investment (simulates banking system)
        self._savings_investment()

        # 2. People receive income and consume → seeds firm revenue
        for person in self.people:
            person.step()

        # 3. Firms process revenue, produce, pay costs, hire/fire
        for firm in self.firms:
            firm.step()

        # 4. Government step (spending, hiring, stabilizers, snapshot, then reset)
        self.government.step(self.gov_finance_history)

        # 5. Infrastructure multiplier: gov workers boost target sectors
        self._apply_infrastructure_multiplier()

        # Compute metrics
        self._update_metrics()

        # Gradual AI automation
        if (self.ai_shock_year and not self.ai_shock_applied
                and self.month >= self.ai_shock_year * 12):
            self.ai_shock_applied = True
            self.ai_scenario = self.ai_scenario
            self.post_shock_month = 0

        if not self.ai_shock_applied:
            self.ai_adoption_history.append({})

        if self.ai_shock_applied:
            self.post_shock_month += 1
            # AI capability grows 10% per year (compounding), representing GPT-4→5→6 jumps
            # Capped at 5x to prevent runaway productivity that empties sectors
            self.ai_capability_multiplier = min(
                S.AI_CAPABILITY_CAP,
                self.ai_capability_multiplier * (1 + S.AI_CAPABILITY_GROWTH_RATE / 12),
            )
            self._gradual_ai_step()
            self._record_ai_adoption()

    def _savings_investment(self):
        """Recycle aggregate savings back into the economy as investment.

        In a real economy, household savings are deposited in banks which
        lend to firms for capital investment, closing the circular flow.
        Without this, savings are a permanent leakage that causes deflation.
        """
        total_positive_savings = sum(
            p.savings for p in self.people if p.savings > 0
        )
        if total_positive_savings <= 0:
            return

        # Banks lend a fraction of deposits to firms as investment demand
        investment = total_positive_savings * S.SAVINGS_INVESTMENT_RATE
        # Distribute as B2B revenue proportional to firm size
        total_emp = sum(len(f.employees) for f in self.firms)
        if total_emp > 0:
            for firm in self.firms:
                share = len(firm.employees) / total_emp
                firm.b2b_revenue += investment * share
        elif self.firms:
            per_firm = investment / len(self.firms)
            for firm in self.firms:
                firm.b2b_revenue += per_firm

    def _update_confidence(self):
        # Mean-reverting random walk
        shock = self.random.gauss(0, S.CONFIDENCE_VOLATILITY)
        reversion = S.CONFIDENCE_MEAN_REVERSION * (1.0 - self.confidence)
        self.confidence += reversion + shock

        # Gini penalty
        if self.gini > S.GINI_CONFIDENCE_THRESHOLD:
            self.confidence -= S.GINI_CONFIDENCE_PENALTY

        self.confidence = np.clip(self.confidence, S.CONFIDENCE_MIN, S.CONFIDENCE_MAX)

    def _apply_infrastructure_multiplier(self):
        """Gov workers boost productivity of target sectors."""
        gov_employees = sum(
            len(f.employees) for f in self.firms_by_sector.get("government", [])
        )
        ratio = gov_employees / max(1, S.GOV_BASELINE_EMPLOYMENT)

        for sector, cfg in S.GOV_INFRASTRUCTURE_TARGETS.items():
            # Diminishing returns: 1 + (max_boost - 1) * (1 - e^(-sensitivity * ratio))
            boost = 1.0 + (cfg["max_boost"] - 1.0) * (1 - np.exp(-cfg["sensitivity"] * ratio))
            for firm in self.firms_by_sector.get(sector, []):
                firm.infrastructure_boost = boost

    def _update_metrics(self):
        gdp = metrics.compute_gdp(self)
        self.gdp_history.append(gdp)
        self.gdp_peak = max(self.gdp_peak, gdp)

        # GDP emergency brake
        if gdp < self.gdp_peak * (1 - S.GDP_DROP_THRESHOLD):
            self.gdp_emergency_brake = True
        else:
            self.gdp_emergency_brake = False

        self.unemployment_rate = metrics.compute_unemployment_rate(self)
        self.unemployment_history.append(self.unemployment_rate)

        price_idx = np.mean([f.price_level for f in self.firms])
        self.price_index_history.append(price_idx)
        self.inflation_rate = metrics.compute_inflation(self)
        self.inflation_history.append(self.inflation_rate)

        self.gini = metrics.compute_gini(self)
        self.gini_history.append(self.gini)

        self.avg_wage = metrics.compute_avg_wage(self)
        self.wage_history.append(self.avg_wage)

        self.avg_savings = np.mean([p.savings for p in self.people]) if self.people else 5000

        self.social_stability_index = metrics.compute_social_stability(self)
        self.social_stability_history.append(self.social_stability_index)

        b2b = metrics.compute_b2b_volume(self)
        self.b2b_volume_history.append(b2b)

        self.sector_output_history.append(metrics.compute_sector_output(self))
        self.sector_employment_history.append(metrics.compute_sector_employment(self))
        self.sector_productivity_history.append(metrics.compute_sector_productivity(self))
        self.sector_wage_history.append(metrics.compute_avg_wage_by_sector(self))
        self.savings_rate_history.append(metrics.compute_savings_rate(self))
        self.consumer_spending_history.append(metrics.compute_consumer_spending(self))
        self.confidence_history.append(self.confidence)
        self.basket_affordability_history.append(metrics.compute_basket_affordability(self))

    def _ai_adoption_curve(self, months_elapsed, midpoint, steepness):
        """S-curve (logistic) adoption: returns 0→1 over time."""
        return 1.0 / (1.0 + np.exp(-steepness * (months_elapsed - midpoint)))

    def _gradual_ai_step(self):
        """Apply gradual AI automation each month using S-curve adoption."""
        profiles = S.AI_SECTOR_PROFILES.get(self.ai_scenario, {})
        t = self.post_shock_month

        for sector_name, profile in profiles.items():
            adoption = self._ai_adoption_curve(
                t, profile["midpoint"], profile["steepness"]
            )
            firms = self.firms_by_sector.get(sector_name, [])
            if not firms:
                continue

            # Gradual productivity boost: base + adoption * (max_boost - 1) * capability multiplier
            effective_boost = profile["max_boost"] * self.ai_capability_multiplier
            target_prod = S.SECTORS[sector_name]["productivity"] * (
                1.0 + adoption * (effective_boost - 1.0)
            )
            for firm in firms:
                # Smoothly ramp productivity toward target
                firm.productivity += (target_prod - firm.productivity) * 0.1
                if adoption > 0.1:
                    firm.ai_boosted = True

            # Gradual displacement: each month, probabilistically displace
            # workers based on the *change* in adoption (derivative of S-curve)
            # This creates a wave of layoffs peaking around the midpoint
            if t > 1:
                prev_adoption = self._ai_adoption_curve(
                    t - 1, profile["midpoint"], profile["steepness"]
                )
                delta_adoption = adoption - prev_adoption
                target_displaced = profile["max_displacement"] * delta_adoption

                for firm in firms:
                    if not firm.employees:
                        continue
                    # Expected layoffs this month from this firm
                    n_to_fire = target_displaced * len(firm.employees)
                    # Probabilistic: fire 1 if random < fractional part, plus integer part
                    actual_fires = int(n_to_fire)
                    if self.random.random() < (n_to_fire - actual_fires):
                        actual_fires += 1
                    actual_fires = min(actual_fires, max(0, len(firm.employees) - 1))

                    for _ in range(actual_fires):
                        if len(firm.employees) <= 1:
                            break
                        emp = firm.employees[-1]
                        emp.employed = False
                        emp.employer = None
                        emp.sector_skill = S.RETRAINING_SKILL_PENALTY
                        firm.employees.remove(emp)

        # In full scenario: AI captures some new hiring in information sector
        if self.ai_scenario == "full":
            info_firms = self.firms_by_sector.get("information", [])
            for firm in info_firms:
                if firm.wants_to_hire and self.random.random() < S.AI_FULL_CAPTURE_RATE:
                    firm.wants_to_hire = False

    def _record_ai_adoption(self):
        """Record current AI adoption level per sector."""
        profiles = S.AI_SECTOR_PROFILES.get(self.ai_scenario, {})
        t = self.post_shock_month
        adoption = {}
        for sector_name, profile in profiles.items():
            level = self._ai_adoption_curve(t, profile["midpoint"], profile["steepness"])
            adoption[sector_name] = round(level, 4)
        # Also record capability multiplier
        adoption["_capability"] = round(self.ai_capability_multiplier, 4)
        self.ai_adoption_history.append(adoption)

    def get_annual_summary(self, year):
        """Return dict summarizing the year's metrics."""
        start = (year - 1) * 12
        end = year * 12
        if end > len(self.gdp_history):
            end = len(self.gdp_history)
        if start >= end:
            return None

        gdp_slice = self.gdp_history[start:end]
        unemp_slice = self.unemployment_history[start:end]
        infl_slice = self.inflation_history[start:end]
        gini_slice = self.gini_history[start:end]
        wage_slice = self.wage_history[start:end]
        ss_slice = self.social_stability_history[start:end]

        return {
            "year": year,
            "avg_gdp": np.mean(gdp_slice),
            "avg_unemployment": np.mean(unemp_slice),
            "avg_inflation": np.mean(infl_slice),
            "avg_gini": np.mean(gini_slice),
            "avg_wage": np.mean(wage_slice),
            "avg_social_stability": np.mean(ss_slice),
            "end_gdp": gdp_slice[-1],
            "end_unemployment": unemp_slice[-1],
            "end_gini": gini_slice[-1],
        }

    def get_monthly_dataframe(self):
        """Return pandas DataFrame of monthly metrics."""
        import pandas as pd
        n = len(self.gdp_history)
        data = {
            "month": list(range(1, n + 1)),
            "gdp": self.gdp_history,
            "unemployment": self.unemployment_history,
            "inflation": self.inflation_history,
            "gini": self.gini_history,
            "avg_wage": self.wage_history,
            "social_stability": self.social_stability_history,
            "b2b_volume": self.b2b_volume_history,
            "savings_rate": self.savings_rate_history,
            "confidence": self.confidence_history,
        }
        return pd.DataFrame(data)

    def get_agent_dataframe(self):
        """Return pandas DataFrame of agent-level data at current state."""
        import pandas as pd
        rows = []
        for p in self.people:
            rows.append({
                "agent_id": p.unique_id,
                "type": "person",
                "sector": p.sector,
                "employed": p.employed,
                "wage": p.wage,
                "savings": p.savings,
                "age": p.age,
                "skill": p.sector_skill,
                "months_unemployed": p.months_unemployed,
                "health_penalty": p.health_penalty,
                "income": p.income_this_month,
                "consumption": p.consumption_this_month,
            })
        for f in self.firms:
            rows.append({
                "agent_id": f.unique_id,
                "type": "firm",
                "sector": f.sector,
                "employees": len(f.employees),
                "revenue": f.total_revenue,
                "cash": f.cash,
                "price_level": f.price_level,
                "productivity": f.productivity,
                "ai_boosted": f.ai_boosted,
            })
        return pd.DataFrame(rows)

    def get_person_histories(self):
        """Return list of person summaries with columnar histories (compact)."""
        people = []
        for p in self.people:
            if not p.history:
                continue
            # Columnar format: arrays instead of objects-per-month
            h = p.history
            people.append({
                "id": p.unique_id,
                "initial_sector": p.initial_sector,
                "initial_age": int(h[0]["age"]),
                "wage_multiplier": round(p.wage_multiplier, 2),
                "h": {
                    "sector": [r["sector"] for r in h],
                    "employed": [r["employed"] for r in h],
                    "wage": [int(r["wage"]) for r in h],
                    "income": [int(r["income"]) for r in h],
                    "savings": [int(r["savings"]) for r in h],
                    "skill": [round(r["skill"], 2) for r in h],
                    "health": [round(r["health"], 2) for r in h],
                },
            })
        return people
