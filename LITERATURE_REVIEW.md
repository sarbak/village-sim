# Literature Review: Agent-Based Models of AI-Driven Economic Disruption

A survey of ABM literature grounding the Village Economy Simulation (100 agents, 9 sectors, AI shock with S-curve adoption, testing government hiring vs UBI vs laissez-faire).

---

## 1. Canonical ABM Economics Models

### Foundational Works

**Schelling, T.C. (1971). "Dynamic Models of Segregation." Journal of Mathematical Sociology, 1(2), 143-186.**
- Modeled: Residential segregation using simple agent preferences on a grid.
- Key finding: Mild individual preferences for same-type neighbors produce extreme macro-level segregation -- the first demonstration that simple micro-rules generate surprising macro-patterns.
- Relevance: Methodological ancestor of all economic ABMs. Establishes that emergent phenomena need not be assumed in equilibrium but can arise from interaction. Our model follows this tradition: macro-level GDP/unemployment dynamics emerge from 100 agents' micro-decisions.

**Epstein, J.M. & Axtell, R.L. (1996). Growing Artificial Societies: Social Science from the Bottom Up. MIT Press.**
- Modeled: "Sugarscape" -- agents on a landscape gathering resources, trading, reproducing, fighting.
- Key finding: Wealth inequality (skewed distributions), trade networks, cultural transmission, and conflict all emerge from simple behavioral rules without top-down imposition.
- Relevance: Established the "generative" approach to social science -- if you can grow it, you've explained it. Our model's emergent Gini coefficient and sector dynamics follow this philosophy.

**Axtell, R.L. (2001). "Zipf Distribution of U.S. Firm Sizes." Science, 293(5536), 1818-1820.**
- Modeled: Firm formation as agents endogenously group into production units.
- Key finding: The empirical Zipf distribution of firm sizes (a power law where the frequency of firms is inversely proportional to their size) emerges naturally from agent interactions without assuming any particular firm size distribution.
- Relevance: Demonstrated that ABMs can reproduce deep empirical regularities that standard models must assume exogenously. Our firm size distribution (1-3 firms per sector, heterogeneous employment) should be validated against this benchmark.

**Tesfatsion, L. (2002). "Agent-Based Computational Economics: Growing Economies from the Bottom Up." Artificial Life, 8(1), 55-82.** Also: Tesfatsion, L. (2006). "Agent-Based Computational Economics: A Constructive Approach to Economic Theory." In Handbook of Computational Economics, Vol. 2.
- Modeled: Theoretical framework for Agent-based Computational Economics (ACE) as a methodology.
- Key contribution: Defined ACE as the computational study of economic processes modeled as dynamic systems of interacting agents. Argued that equilibrium should be an outcome, not an assumption. Maintained a comprehensive ACE resource website at Iowa State for two decades.
- Relevance: Our model is squarely in the ACE tradition -- equilibrium (or disequilibrium) emerges from agent interactions rather than being imposed by a social planner or Walrasian auctioneer.

### Macro-ABM Milestones

**Dosi, G., Fagiolo, G., & Roventini, A. (2010). "Schumpeter meeting Keynes: A policy-friendly model of endogenous growth and business cycles." Journal of Economic Dynamics and Control, 34(9), 1748-1767.** This is the first paper in the "K+S" (Keynes+Schumpeter) model series.
- Modeled: A two-sector economy (capital goods and consumption goods) with heterogeneous firms, endogenous innovation, and Keynesian demand dynamics.
- Key finding: The model endogenously generates long-run growth together with business cycles and major crises. Reproduces numerous macroeconomic stylized facts (GDP growth rates, unemployment persistence, pro-cyclical productivity). Demonstrates strong complementarities between Schumpeterian (innovation/supply) policies and Keynesian (demand/fiscal) policies.
- Relevance: The most influential macro-ABM series. Our model's sector structure, firm dynamics, and policy experiments are directly comparable. The K+S finding that supply-side and demand-side policies are complementary is directly testable in our framework.

**Delli Gatti, D., Gaffeo, E., Gallegati, M., Giulioni, G., & Palestrini, A. (2008). Emergent Macroeconomics: An Agent-Based Approach to Business Fluctuations. Springer.** Also: **Delli Gatti, D., Desiderio, S., Gaffeo, E., Cirillo, P., & Gallegati, M. (2011). Macroeconomics from the Bottom-up. Springer.**
- Modeled: Macroeconomic fluctuations arising from interactions among heterogeneous firms and banks connected via credit networks.
- Key finding: Business cycles and financial crises emerge from the network of credit relationships. Bankruptcy cascades propagate through supply chains. The financial accelerator operates through heterogeneous balance sheets, not representative agents.
- Relevance: Our model's firm bankruptcy mechanism (12 months negative cash) and inter-sector I/O matrix create similar network propagation channels. The finding that heterogeneous firm balance sheets matter supports our approach of tracking individual firm cash.

**Lengnick, M. (2013). "Agent-based macroeconomics: A baseline model." Journal of Economic Behavior & Organization, 86, 102-120.**
- Modeled: A deliberately minimal closed economy with households and firms, using simple adaptive behavioral rules.
- Key finding: Despite extreme simplicity, the model reproduces: cyclical GDP swings, involuntary unemployment, Phillips and Beveridge curves, right-skewed firm size distribution, price change frequency of 9-12% per month, and dynamic correlation structure between output and inflation. Equilibrium emerges endogenously rather than being assumed.
- Relevance: **This is the closest methodological ancestor of our model.** Lengnick explicitly designed a "baseline" ABM to show that a small, simple model can generate realistic macro dynamics. Our 100-agent, 20-firm model follows this design philosophy. Lengnick's validation approach (matching stylized facts rather than point estimates) is the appropriate standard for our model.

**Dawid, H., Gemkow, S., Harting, P., van der Hoog, S., & Neugart, M. (2014). "The Eurace@Unibi Model: An Agent-Based Macroeconomic Model for Economic Policy Analysis." Bielefeld Working Papers in Economics and Management, No. 05-2014.**
- Modeled: A large-scale macroeconomic model with households, consumption goods firms, banks, a capital goods firm, central bank, and government operating across labor, goods, credit, and financial markets.
- Key finding: Wage-setting mechanisms (centralized vs. decentralized) significantly affect industry dynamics and growth. Wages follow productivity with speed depending on workers' general skill levels. Decentralized matching in labor markets generates realistic unemployment dynamics.
- Relevance: The Eurace@Unibi model's labor market with skill-dependent matching and wage-setting is more sophisticated than ours but validates the approach of heterogeneous worker skills affecting labor market outcomes. Their finding on decentralized vs. centralized wage setting is relevant to our policy comparison.

**Caiani, A., Godin, A., Caverzasi, E., Gallegati, M., Kinsella, S., & Stiglitz, J.E. (2016). "Agent based-stock flow consistent macroeconomics: Towards a benchmark model." Journal of Economic Dynamics and Control, 69, 375-408.**
- Modeled: Combined agent-based and stock-flow consistent (SFC) approaches to create a macroeconomic framework where every financial flow has a corresponding stock and all accounts balance.
- Key finding: SFC accounting discipline prevents the "black holes" that plague some ABMs (money appearing or disappearing). The model demonstrates that the financial crisis exposed failures of DSGE models and that ABM+SFC provides a more realistic alternative.
- Relevance: Our model should ensure stock-flow consistency -- money paid as wages should equal money received by workers; taxes collected should equal government revenue. This paper provides the accounting discipline standard.

**Haldane, A.G. & Turrell, A.E. (2018). "An interdisciplinary model for macroeconomics." Oxford Review of Economic Policy, 34(1-2), 219-251.**
- Modeled: A methodological argument (from the Bank of England's Chief Economist) for using ABMs alongside DSGE models for policy analysis.
- Key contribution: Argued that ABMs are suited for questions where complexity, heterogeneity, networks, and heuristics play important roles. Critiqued DSGE assumptions of homogeneous, optimizing agents in equilibrium. Endorsed ABMs as complementary policy tools.
- Relevance: Provides institutional legitimacy for our approach. If the Bank of England argues ABMs are appropriate for policy analysis, our model comparing policy responses to AI disruption is methodologically defensible.

### Comprehensive Survey

**Axtell, R.L. & Farmer, J.D. (2025). "Agent-Based Modeling in Economics and Finance: Past, Present, and Future." Journal of Economic Literature, 63(1), 197-287.**
- This is the definitive survey of ABM in economics, published in the top economics literature journal. It reviews ABM applications across markets, industrial organization, labor, macro, development, public policy, and environmental economics. It presents a vision for how ABMs might build more realistic models of the economy.
- Relevance: The publication of this survey in JEL signals that ABMs have achieved mainstream acceptance in economics. Our model should be positioned relative to the research agenda described here.

---

## 2. ABMs Studying AI/Automation Displacement

### Task-Based Theoretical Frameworks (Non-ABM but Essential Background)

**Autor, D.H., Levy, F., & Murnane, R.J. (2003). "The Skill Content of Recent Technological Change: An Empirical Exploration." Quarterly Journal of Economics, 118(4), 1279-1333.**
- Framework: Classified tasks as routine (codifiable, automatable) vs. non-routine (manual or abstract/cognitive). Routine tasks can be performed by machines; non-routine tasks require human flexibility.
- Key finding: Technology substitutes for routine tasks (displacing middle-skill workers) while complementing non-routine abstract tasks (benefiting high-skill workers). This creates job polarization.
- Relevance: Our sector-level automation probabilities implicitly encode a task-based view. Sectors with more routine tasks (agriculture, manufacturing) have higher AI displacement rates than those requiring non-routine judgment (healthcare, education).

**Acemoglu, D. & Restrepo, P. (2018). "Artificial Intelligence, Automation and Work." NBER Working Paper No. 24196.** Also: **(2019). "Automation and New Tasks: How Technology Displaces and Reinstates Labor." Journal of Economic Perspectives, 33(2), 3-30.**
- Framework: A formal task-based model with three effects: (1) displacement effect -- automation replaces labor in existing tasks, reducing labor demand; (2) productivity effect -- cost savings from automation increase demand for labor in non-automated tasks; (3) reinstatement effect -- creation of new tasks where labor has a comparative advantage.
- Key finding: The net effect on labor depends on the balance between displacement and reinstatement. If new task creation is slow relative to automation, wages fall and labor share declines. "AI is not destiny, but a set of choices constrained by costs, organizational design, and policy."
- Relevance: **This is the most important theoretical framework for our model.** Our S-curve AI adoption implements the displacement effect. Our model should also capture reinstatement (new sectors/tasks emerging) and productivity effects (lower prices stimulating demand). The Acemoglu-Restrepo finding that policy choices matter directly motivates our three-policy comparison.

### Agent-Based Models of Automation and Labor

**Dosi, G., Pereira, M.C., Roventini, A., & Virgillito, M.E. (2022). "Technological paradigms, labour creation and destruction in a multi-sector agent-based model." Research Policy, 51(10), 104565.** Also: **Dosi, G., Pereira, M.C., Roventini, A., & Virgillito, M.E. (2022). "A complexity view on the future of work." In Apfeld & Goodman (eds.), The Routledge Handbook of the Future of Work.**
- Modeled: Extended the K+S model to a multi-sector setting with endogenous arrival of technological paradigms. Different sectors experience different forms of technical change (labor-saving vs. labor-creating). New sectors emerge endogenously.
- Key finding: The relationship between technical change and employment is modulated by demand patterns, income distribution, structural change, and labor market organization. Findings on technological unemployment result from technologies leading to both the destruction of sectors and the emergence of new sectors. The net effect depends critically on demand-side dynamics.
- Relevance: **The most directly comparable published work to our model.** Multi-sector, agent-based, studying automation's employment effects. Our model should be positioned as a simplified version of this framework with explicit policy comparison. Their finding that demand dynamics mediate the automation-employment relationship supports our consumption-driven demand mechanism.

**Vermeulen, B., Pyka, A., & Saviotti, P.P. (2020). "The role of automation in reducing unemployment: Evidence from an agent-based model with multiple sectors." (LEM Working Paper)** Also related: **Ciarli, T., Lorentz, A., Savona, M., & Valente, M. (2010). "The effect of consumption and production structure on growth and distribution. A micro to macro model." Metroeconomica, 61(1), 180-218.**
- Modeled: Agent-based models with multiple sectors and occupations investigating productivity increases, creation of new sectors, and their effects on employment and wages. Various policies tested to mitigate negative consequences of automation on workers.
- Key finding: Automation can trigger structural change from manufacturing to services, increasing the share of high-skilled and low-skilled occupations while reducing middle-skilled ones (polarization). Minimum wage policy can slow structural change, boost aggregate productivity, and accelerate automation within manufacturing.
- Relevance: Validates our multi-sector approach. Their finding on polarization suggests we should track not just overall unemployment but skill-level distribution of displacement.

**Mellacher, P. & Scheuer, T. (2022). "Effects of technological change and automation on industry structure and (wage-)inequality: insights from a dynamic task-based model." Journal of Evolutionary Economics, 32, 1-35.**
- Modeled: An agent-based simulation framework combining task-based automation with industry dynamics. Different types of automation have different consequences for output, wage distribution, labor share, and industry structure.
- Key finding: The type of automation matters -- automation that replaces routine tasks has different effects than automation that augments complex tasks. Wage inequality increases most when automation is concentrated in middle-skill routine tasks.
- Relevance: Supports our sector-heterogeneous AI profiles. Different sectors in our model experience AI differently (some displaced, some augmented), which should produce differential wage and employment effects.

**Silva, S.T., Valente, J.M.S., & Teixeira, A.A.C. (2019). "Innovation and Employment: An Agent-Based Approach." Journal of Artificial Societies and Social Simulation, 22(1), 8.**
- Modeled: The relationship between innovation, firm dynamics, and employment using an ABM where firms innovate, enter, and exit.
- Key finding: Innovation creates both job destruction (in firms that lose competitive advantage) and job creation (in innovating firms and new entrants). The net effect depends on the speed of innovation diffusion and the flexibility of the labor market.
- Relevance: Our AI shock is essentially a massive innovation wave. The finding that labor market flexibility mediates the net employment effect of innovation supports comparing rigid (laissez-faire) vs. flexible (government hiring) labor market responses.

### The Productivity-Employment Paradox

**Autor, D.H. (2015). "Why Are There Still So Many Jobs? The History and Future of Workplace Automation." Journal of Economic Perspectives, 29(3), 3-30.**
- Not an ABM, but essential context. Autor argues that automation has historically been complementary to labor in aggregate, but acknowledges that the current wave of AI may be different because it targets cognitive tasks previously thought safe.
- Relevance: Our model can test whether the historical pattern holds -- whether AI adoption in our village produces the "paradox" of GDP growth alongside rising unemployment.

**The GDP-growth-with-mass-unemployment paradox** has been explored in several theoretical models:
- Acemoglu & Restrepo (2019) show formally that if automation proceeds faster than new task creation, you get rising output with falling labor share.
- The K+S multi-sector model (Dosi et al. 2022) finds that without sufficient demand-side compensation, productivity gains do not translate to employment gains.
- Our model is positioned to reproduce this finding: AI boosts firm productivity (GDP rises) while displacing workers (unemployment rises), with the gap determined by policy response.

### LLM-Era Models

**Piao, J., et al. (2025). "AgentSociety: Large-Scale Simulation of LLM-Driven Generative Agents Advances Understanding of Human Behaviors and Society." arXiv:2502.08691.**
- Modeled: 10,000+ LLM-driven agents simulating social and economic interactions. Replicated four real-world social experiments including UBI policies.
- Key finding: UBI significantly elevated consumption levels and reduced depressive symptoms. The framework successfully reproduces behaviors observed in real-world UBI experiments.
- Relevance: Represents the new frontier of ABM where agents are powered by language models rather than rule-based heuristics. Validates the UBI-as-policy-response research direction. However, LLM-agent models face different challenges (interpretability, cost, reproducibility) than our rule-based approach.

---

## 3. ABMs Studying UBI vs. Other Policy Responses

### Direct Comparisons

The literature on ABMs directly comparing UBI, government employment, and laissez-faire is **thin but growing**. Most comparative work exists in theoretical/analytical economics rather than computational simulation.

**AgentSociety UBI Experiments (Piao et al. 2025, cited above)**
- Simulated $1,000/month UBI in a Texas-calibrated economy with 10,000+ LLM agents.
- Compared control (no UBI) vs. treatment (UBI) groups.
- Finding: UBI elevated consumption, reduced inequality measures, and improved well-being indicators.
- Limitation: Did not compare UBI to alternative interventions (job guarantee, targeted retraining).

**Dosi, G., Fagiolo, G., Napoletano, M., & Roventini, A. (2013). "Income distribution, credit and fiscal policies in an agent-based Keynesian model." Journal of Economic Dynamics and Control, 37(8), 1598-1625.**
- Modeled: Fiscal policy experiments in the K+S framework, including transfer payments, unemployment benefits, and government spending.
- Key finding: Fiscal austerity worsens recessions. Generous unemployment benefits stabilize demand and reduce the depth of downturns. Progressive taxation reduces inequality without significantly harming growth.
- Relevance: While not explicitly comparing UBI to job guarantees, this paper tests the demand-stabilization mechanisms that underpin both policies. Their finding that transfer payments stabilize aggregate demand supports the hypothesis that UBI prevents demand collapse during automation shocks.

**Dosi, G., Pereira, M.C., Roventini, A., & Virgillito, M.E. (2018). "The Labour-Augmented K+S Model: A Laboratory for the Analysis of Institutional and Policy Regimes." LEM Working Paper.**
- Modeled: Labor market institutional regimes (flexibility vs. rigidity) within the K+S framework. Tested the effects of unemployment benefits, minimum wages, and active labor market policies.
- Key finding: Hysteresis (persistent unemployment after shocks) is endogenous and pervasive. Flexible labor markets do NOT recover faster from shocks -- in fact, labor market rigidities (minimum wages, employment protection) can improve long-run outcomes by preventing demand collapse.
- Relevance: **Directly supports our hypothesis that laissez-faire (flexible, no intervention) may perform worse than active policy.** The finding on hysteresis is critical -- our model should check whether unemployment becomes self-reinforcing through demand destruction.

### Analytical/Theoretical Comparisons (Non-ABM)

**Tcherneva, P.R. (2018). "The Job Guarantee: Design, Jobs, and Implementation." Levy Economics Institute Working Paper No. 902.**
- Argued that a Job Guarantee (JG) is superior to UBI because: (1) it produces public goods, (2) it maintains work skills and social connections, (3) it acts as an automatic stabilizer anchored to full employment rather than a fixed payment, (4) it is less inflationary because it adds productive capacity.
- Relevance: Provides the theoretical basis for why our "government hiring" policy might outperform UBI. Our model can test these claims computationally.

**Hoynes, H.W. & Rothstein, J. (2019). "Universal Basic Income in the United States and Advanced Countries." Annual Review of Economics, 11, 929-958.**
- Survey of UBI economics finding: UBI's fiscal cost is enormous (a $12,000/year UBI in the US costs ~$3 trillion annually). Labor supply effects are modest in experiments but may differ at scale. UBI is less targeted than existing programs.
- Relevance: Our model's fiscal sustainability tracking (government budget under UBI vs. job guarantee) tests these cost concerns computationally.

**IMF Working Paper 18/273 (Francese & Prady, 2018). "Universal Basic Income: Debate and Impact Assessment."**
- Found that UBI can reduce poverty and inequality but is fiscally expensive. The fiscal cost depends critically on the UBI level and the tax base. In developing countries, a UBI may be more administratively feasible than means-tested programs.
- Relevance: Calibration reference for fiscal parameters in our UBI scenario.

### What's Missing in the Literature

No published ABM directly compares all three of: (1) UBI, (2) government-as-employer-of-last-resort, and (3) laissez-faire, in the context of AI-driven automation. **This is a genuine gap our model fills.** The closest work is the K+S labor-augmented model comparing institutional regimes, but it does not include UBI or AI-specific automation shocks.

---

## 4. The "Strength Trap" Concept

### Direct Precedents

The specific idea that **moderate disruption is harder to recover from than extreme disruption** does not appear as a named concept in economics. However, several literatures contain closely related ideas:

**Levinthal, D.A. & March, J.G. (1993). "The Myopia of Learning." Strategic Management Journal, 14(S2), 95-112.** Also: **Siggelkow, N. & Levinthal, D.A. (2005). "Escaping Real (Non-Benign) Competency Traps." Strategic Organization, 3(1), 85-96.**
- Concept: Organizations become trapped in local optima because incremental learning reinforces existing competencies. Moderate success prevents the radical restructuring needed to reach a global optimum. Complete failure forces exploration.
- Key mechanism: Moderate performance ("good enough") prevents the organizational restructuring that would be triggered by crisis. A competency trap is where current capabilities are "good enough" to prevent search for better alternatives but "bad enough" to produce suboptimal long-run outcomes.
- Relevance: **Closest conceptual match.** In our model, 40-60% automation may leave enough of the old economy functioning to prevent radical restructuring (like a massive government jobs program), while 80%+ automation forces a complete policy response. The "good enough to survive, bad enough to stagnate" dynamic is the competency trap applied to macroeconomics.

### Complex Systems and Resilience Theory

**Holling, C.S. (1973). "Resilience and Stability of Ecological Systems." Annual Review of Ecology and Systematics, 4, 1-23.** And: **Gunderson, L.H. & Holling, C.S. (2002). Panarchy: Understanding Transformations in Human and Natural Systems. Island Press.**
- Concept: The "adaptive cycle" describes systems moving through four phases: exploitation (growth), conservation (rigidity/efficiency), release (creative destruction), and reorganization. Systems in the conservation phase have high potential and connectedness but LOW resilience -- they are most vulnerable to disruption.
- Key mechanism: A mature, connected system (conservation phase) can be tipped into collapse by moderate perturbation, whereas a system in the reorganization phase is already restructuring and can absorb shocks. The "revolt" connection in panarchy means small-scale disruptions can cascade up to large-scale collapse.
- Relevance: Our village economy in steady state is in the "conservation phase" -- efficient but brittle. A moderate AI shock may trigger the "release" phase (creative destruction) without providing enough force for "reorganization." An extreme shock may push through to reorganization faster. This is the panarchy framing of our "Strength Trap."

**Scheffer, M. (2009). Critical Transitions in Nature and Society. Princeton University Press.**
- Concept: Systems near tipping points exhibit "critical slowing down" -- they recover from small perturbations increasingly slowly until a threshold is crossed and the system shifts to an alternative stable state.
- Key mechanism: Near a bifurcation point, moderate perturbations can push a system into a prolonged transition zone where it is neither in the old state nor the new one. Very large perturbations may push it cleanly to the new state.
- Relevance: The "Strength Trap" may be a critical transition phenomenon. Moderate AI adoption pushes the economy near but not past the tipping point, trapping it in a slow-recovery zone. High AI adoption pushes it past the tipping point to a new equilibrium (fully automated economy with policy support).

### The Intermediate Disturbance Hypothesis (Ecology)

**Connell, J.H. (1978). "Diversity in Tropical Rain Forests and Coral Reefs." Science, 199(4335), 1302-1310.**
- The ecological IDH states that biodiversity peaks at intermediate disturbance levels. Low disturbance allows competitive exclusion (dominance by a few species). High disturbance eliminates most species. Intermediate disturbance maintains diversity by preventing either extreme.
- Relevance: A loose analogy -- intermediate AI disruption may maintain economic "diversity" (multiple struggling sectors coexisting) in a way that prevents efficient restructuring. But this analogy inverts the IDH (intermediate disturbance is bad in our case, not good), so use cautiously.

### Phase Transitions in Economic ABMs

**Gualdi, S., Tarzia, M., Zamponi, F., & Bouchaud, J.P. (2015). "Tipping points in macroeconomic agent-based models." Journal of Economic Dynamics and Control, 50, 29-61.**
- Modeled: Phase transitions in a macroeconomic ABM where small parameter changes produce qualitative shifts in economic behavior (from full employment to mass unemployment).
- Key finding: The transition between good and bad economic states can be abrupt (first-order phase transition) with a region of bistability where both states are possible. The economy can get "stuck" in the bad state even after the shock is reversed.
- Relevance: **Directly supports the Strength Trap hypothesis.** If there is a phase transition between "functioning economy" and "disrupted economy," moderate disruption may push the system into the bistable region where recovery is hardest. Either staying in the old state (no disruption) or cleanly transitioning to the new state (extreme disruption + policy) may produce better outcomes than being stuck in between.

### Positioning the Strength Trap

Our "Strength Trap" concept is best positioned as a **synthesis** of:
1. Competency traps (Levinthal & March) -- moderate disruption prevents necessary restructuring
2. Panarchy's conservation-phase brittleness (Holling) -- the pre-shock economy is rigid
3. Critical transitions and bistability (Scheffer, Gualdi et al.) -- moderate shocks trap the system between states
4. Phase transitions in macro-ABMs (Gualdi et al.) -- non-linear, non-monotonic responses to parametric shocks

This synthesis is, to our knowledge, **novel in the context of AI automation economics.** Claim it as a contribution.

---

## 5. Key Parameters and Their Empirical Basis

### 5.1 Job Search and Matching Rates

**Diamond, P.A. (1982), Mortensen, D.T. (1982), Pissarides, C.A. (1985). The DMP matching framework.**
- Standard matching function: M = A * U^alpha * V^(1-alpha), where M = matches, U = unemployed, V = vacancies, A = matching efficiency, alpha ~ 0.5-0.7.
- Empirical calibrations from the DMP literature:
  - **Monthly job-finding rate**: 0.25-0.45 per month for the US (Shimer 2005, "The Cyclicality of Hires, Separations, and Job-to-Job Transitions." AER, 95(4), 25-49)
  - **Monthly separation rate**: 0.03-0.04 per month (Shimer 2005)
  - **Quarterly job-finding rate**: ~0.70 (i.e., ~70% of unemployed find a job within a quarter)
- ABM implementations typically use simplified matching: each unemployed agent has a per-period probability of encountering a vacancy, calibrated to match empirical unemployment duration (median ~2-3 months in the US during normal times, longer during recessions).
- **Our model**: Should calibrate job-search success probability to produce steady-state unemployment of 4-6% and average unemployment duration of 2-4 months.

### 5.2 Sector-Switching Costs and Human Capital Depreciation

**Jacobson, L.S., LaLonde, R.J., & Sullivan, D.G. (1993). "Earnings Losses of Displaced Workers." American Economic Review, 83(4), 685-709.**
- Key finding: High-tenure displaced workers suffer long-term earnings losses averaging **25% per year** even after re-employment. Losses persist for 6+ years. Losses are larger when workers switch sectors.
- This is the seminal empirical study on displacement costs.

**Neal, D. (1995). "Industry-Specific Human Capital: Evidence from Displaced Workers." Journal of Labor Economics, 13(4), 653-677.**
- Key finding: Sector-specific human capital accounts for a significant portion of earnings. Workers who switch industries lose 15-25% more than those who find jobs in the same industry.

**Poletaev, M. & Robinson, C. (2008). "Human Capital Specificity: Evidence from the Dictionary of Occupational Titles and Displaced Worker Surveys." Journal of Labor Economics, 26(3), 387-420.**
- Key finding: Task-specific (not just industry-specific) human capital matters. Workers whose new jobs require different task bundles experience the largest wage losses.

**Human capital depreciation during unemployment:**
- **Edin, P.A. & Gustavsson, M. (2008). "Time Out of Work and Skill Depreciation." ILR Review, 61(2), 163-180.** Found skills depreciate at approximately **1-3% per month** of unemployment for cognitive skills.
- **Pollak, A. (2013). "Unemployment, Human Capital Depreciation, and Unemployment Insurance Policy." Journal of Applied Econometrics, 28(5), 840-859.** Estimated monthly skill depreciation of approximately **0.5-1.5%** per month.

**For our model**: A sector-switching wage penalty of 15-25% and a monthly skill depreciation of 1-2% during unemployment are empirically grounded values. The current model's skill range (0.7-1.3) should decay toward 0.7 during extended unemployment.

### 5.3 Price Adjustment Speeds

**Calvo, G.A. (1983). "Staggered Prices in a Utility-Maximizing Framework." Journal of Monetary Economics, 12(3), 383-398.**
- The Calvo parameter theta represents the probability a firm CANNOT adjust prices in a given period.
- Standard DSGE calibration: theta = 0.75 quarterly (firms adjust prices once per year on average).

**Bils, M. & Klenow, P.J. (2004). "Some Evidence on the Importance of Sticky Prices." Journal of Political Economy, 112(5), 947-985.**
- Found prices change every 4.3 months on average (including sales).

**Nakamura, E. & Steinsson, J. (2008). "Five Facts about Prices." Quarterly Journal of Economics, 123(4), 1415-1464.**
- Found prices change every 7-11 months excluding temporary sales. Median duration of regular prices is ~8 months.

**Lengnick (2013)**: The baseline ABM produces price change frequency of 9-12% per month, consistent with empirical data.

**For our model**: Firms should adjust prices with a probability of ~10-15% per month (or equivalently, prices last ~7-10 months on average). This matches both the micro evidence and Lengnick's ABM benchmark.

### 5.4 Firm Entry and Exit Rates

**U.S. Census Bureau, Business Dynamics Statistics (BDS):**
- Firm entry rate: ~10-11% per year (has declined from ~12% in the 1980s to ~8% post-2008).
- Firm exit rate: ~8-9% per year (relatively stable over time).
- Establishment birth rate: ~12-13% per year; death rate: ~10-11%.
- 1-year survival rate for new establishments: ~78-80%.

**OECD Entrepreneurship at a Glance (various years):**
- Entry rates vary by country: US ~10%, UK ~12%, France ~8%, Italy ~6%.
- Exit rates are generally 1-3 percentage points lower than entry rates.
- Higher entry and exit rates in services than in manufacturing.

**For our model**: With 20 firms, a 10% annual entry/exit rate means ~2 firms enter and ~2 exit per year. Given our small scale, firm entry/exit should be event-driven (bankruptcy -> replacement) rather than purely stochastic.

### 5.5 Consumption Functions and MPC

**Kaplan, G. & Violante, G.L. (2022). "The Marginal Propensity to Consume in Heterogeneous Agent Models." Annual Review of Economics, 14, 747-775.** Also NBER Working Paper 30013.
- Key findings:
  - Average quarterly MPC on transitory income: **15-25%** (for shocks of $500-$1,000).
  - MPC varies enormously by wealth: near-zero for wealthy households, near-1.0 for liquidity-constrained ("hand-to-mouth") households.
  - ~30% of US households are "hand-to-mouth" (high MPC).
  - Two-asset models (liquid + illiquid wealth) best capture the MPC distribution.

**Carroll, C.D. (1992). "The Buffer-Stock Theory of Saving." Brookings Papers on Economic Activity, 1992(2), 61-156.** Also: **Carroll, C.D., Slacalek, J., Tokuoka, K., & White, M.N. (2017). "The Distribution of Wealth and the Marginal Propensity to Consume." Quantitative Economics, 8(3), 977-1020.**
- MPC is a declining function of wealth. Bottom wealth quintile MPC ~ 0.5-0.8; top quintile MPC ~ 0.01-0.05.

**Standard ABM consumption functions:**
- Lengnick (2013): Consumption is a function of income and savings, with a target savings-to-income ratio.
- Dosi et al. K+S models: Workers consume a fraction of income (MPC ~ 0.8-0.9 out of wage income) and a smaller fraction of wealth (MPC out of wealth ~ 0.01-0.05).

**For our model**: Agents should consume 80-95% of monthly income (high MPC for low-savings agents, lower for high-savings agents). A buffer-stock rule where agents target savings equal to 3-6 months of expenses is empirically realistic.

---

## 6. Criticisms of Small-N ABMs

### The Scale Debate

**Axtell, R.L. (2000). "Why Agents? On the Varied Motivations for Agent Computing in the Social Sciences." Center on Social and Economic Dynamics Working Paper No. 17.**
- Argued there are three levels of ABM use: (1) simple models for insight/illustration, (2) medium-scale models for qualitative exploration, (3) large-scale models for quantitative prediction.
- Level 1-2 models can be small; level 3 requires large agent populations.
- Relevance: Our 100-agent model is firmly at Level 2 -- qualitative exploration of policy regimes, not quantitative prediction.

### When is 100 Agents Enough?

**Lengnick (2013)** explicitly used a small number of agents (the paper discusses 1,000 households and 100 firms as a baseline but notes results are robust to smaller populations). The justification: the goal is to show that macro patterns emerge from micro interactions, not to make point predictions.

**Richiardi, M. (2017). "The future of agent-based modelling." Eastern Economic Journal, 43, 271-287.**
- Argued that ABM results should be robust to agent count. If doubling the number of agents qualitatively changes results, the model has a scale-dependence problem that needs investigation.
- Recommendation: Run the same model at multiple scales (e.g., 50, 100, 500, 1000 agents) and check that qualitative findings (which policy wins, relative rankings) are preserved.

### Monte Carlo Requirements

**Lee, J.S., Filatova, T., Ligmann-Zielinska, A., et al. (2015). "The complexities of agent-based modeling output analysis." Journal of Artificial Societies and Social Simulation, 18(4), 4.**
- Recommended: At minimum 20-30 Monte Carlo replications per parameter configuration for reliable statistical inference. 50-100 replications preferred for confidence intervals.
- For sensitivity analysis: Latin Hypercube Sampling or Sobol sequences are more efficient than grid search.

**Thiele, J.C., Kurth, W., & Grimm, V. (2014). "Facilitating Parameter Estimation and Sensitivity Analysis of Agent-Based Models." Journal of Artificial Societies and Social Simulation, 17(3), 11.**
- Proposed a structured protocol (ODD+D) for documenting sensitivity analyses. Recommended at least 1,000 simulation runs for global sensitivity analysis.

### Validation Methodology

**Fagiolo, G., Windrum, P., & Moneta, A. (2007). "A Critical Guide to Empirical Validation of Agent-Based Models in Economics." Computational Economics, 30(3), 195-226.** Also: **Windrum, P., Fagiolo, G., & Moneta, A. (2007). "Empirical Validation of Agent Based Models: Alternatives and Prospects." Journal of Artificial Societies and Social Simulation, 10(2), 8.**
- Identified three validation approaches:
  1. **Indirect calibration**: Match stylized facts (qualitative patterns like business cycle properties, firm size distributions).
  2. **Werker-Brenner approach**: Use empirical micro-data to calibrate agent rules, then validate macro outputs.
  3. **History-friendly modeling**: Calibrate to reproduce specific historical episodes.
- For small models, indirect calibration (matching stylized facts) is the appropriate standard. Do not claim quantitative precision.

**Fagiolo, G. & Roventini, A. (2017). "Macroeconomic Policy in DSGE and Agent-Based Models Redux." Journal of Artificial Societies and Social Simulation, 20(1), 1.**
- Surveyed the methodological criticisms of ABMs from the DSGE camp:
  1. **Over-parametrization**: ABMs have too many free parameters, making them unfalsifiable.
  2. **Ad hoc behavioral rules**: Agent decision rules lack micro-foundations.
  3. **Lack of estimation**: Most ABMs are calibrated, not estimated.
  4. **Reproducibility**: Different implementations can yield different results.
- Counter-arguments: DSGE models also have many parameters but hide them in functional forms. ABM behavioral rules can be grounded in experimental economics. Estimation methods for ABMs are advancing (simulated method of moments, Bayesian approaches).

**Guerini, M. & Moneta, A. (2017). "A method for agent-based models validation." Journal of Economic Dynamics and Control, 82, 125-141.**
- Proposed using causal discovery methods (VAR models) to validate that the causal structure of ABM-generated data matches empirical causal structure, not just marginal distributions.

### Specific Criticisms of Small Models

The main criticisms of a 100-agent model are:

1. **Statistical fluctuations**: With only 100 agents, stochastic noise is large relative to signal. A single agent's behavior can meaningfully affect aggregates. Mitigation: run many Monte Carlo replications (50+) and report distributions, not single runs.

2. **Network effects**: With 100 agents, the network of economic interactions is sparse. Some network phenomena (cascading failures, contagion) may not emerge at small scale. Mitigation: acknowledge this limitation; note that our model prioritizes tractability and interpretability over network realism.

3. **Law of large numbers**: Macro patterns rely on aggregation of many micro decisions. With N=100, the law of large numbers provides weak convergence. Mitigation: validate that results are qualitatively stable across different random seeds and at N=200 and N=500.

4. **Sector representation**: With 9 sectors and 100 agents, some sectors have only 5-10 workers. This makes sectoral statistics noisy. Mitigation: focus analysis on aggregate metrics (GDP, total unemployment, Gini) rather than sector-specific statistics.

### Practical Recommendations for Our Model

Based on the literature:
- **Minimum replications**: 30 Monte Carlo runs per policy scenario, preferably 50.
- **Scale robustness check**: Run at N=50, 100, 200, 500 and verify qualitative rankings are preserved.
- **Validation target**: Match stylized facts (Phillips curve, Beveridge curve, Okun's law, right-skewed firm size distribution), not point estimates.
- **Claim calibration**: Position as "qualitative exploration" (Axtell Level 2), not "quantitative prediction."
- **Sensitivity analysis**: Systematically vary key parameters (AI adoption speed, displacement rate, matching efficiency) and report robustness of policy rankings.

---

## 7. Positioning Our Model

### What We Contribute

1. **First ABM directly comparing UBI, government hiring, and laissez-faire** in response to AI automation. The K+S literature compares institutional regimes but not these specific policies. The AgentSociety model tests UBI but not alternatives.

2. **The "Strength Trap" hypothesis** -- that moderate AI disruption produces worse outcomes than extreme disruption -- is a novel prediction synthesizing competency traps, phase transitions, and panarchy theory. No published ABM has explored this non-monotonic response.

3. **Accessible baseline model** following Lengnick (2013)'s philosophy: simple enough to understand completely, complex enough to generate non-trivial dynamics.

### How We Relate to the Literature

| Our Feature | Precedent | Our Contribution |
|---|---|---|
| 100 agents, 9 sectors | Lengnick (2013) baseline | Smaller but multi-sector |
| S-curve AI adoption | Acemoglu & Restrepo (2018, 2019) | ABM implementation of task-based framework |
| Multi-sector automation | Dosi et al. (2022) K+S multi-sector | Simplified version with explicit policy comparison |
| UBI policy | AgentSociety (Piao et al. 2025) | Comparison with alternatives, not just UBI alone |
| Government hiring | Tcherneva (2018) JG theory | Computational test of theoretical claims |
| Firm dynamics + I/O matrix | Caiani et al. (2016) SFC-ABM | Stock-flow consistency in small model |
| Strength Trap | Gualdi et al. (2015) phase transitions | Novel application to AI automation |

### Limitations to Acknowledge

- Small N (100 agents) limits statistical power; compensated by many replications.
- No financial sector or credit markets (present in Delli Gatti, Eurace, K+S models).
- No international trade or open economy dynamics.
- Behavioral rules are heuristic, not estimated from micro-data.
- AI adoption is exogenous (S-curve), not endogenous (firms choosing whether to adopt based on costs).

---

## Key Sources for Citation

### Essential (cite in any paper):
1. Axtell & Farmer (2025) - JEL survey establishing ABM legitimacy
2. Lengnick (2013) - Baseline model methodology
3. Acemoglu & Restrepo (2018, 2019) - Task-based automation framework
4. Dosi et al. (2022) - Multi-sector automation ABM
5. Haldane & Turrell (2018) - Institutional endorsement of ABM for policy

### Important (cite for specific sections):
6. Epstein & Axtell (1996) - Sugarscape / generative social science
7. Dosi et al. (2010, 2013) - K+S model series
8. Caiani et al. (2016) - SFC-ABM benchmark
9. Jacobson, LaLonde, Sullivan (1993) - Displacement costs
10. Kaplan & Violante (2022) - MPC heterogeneity
11. Fagiolo & Roventini (2017) - ABM vs DSGE methodology
12. Gualdi et al. (2015) - Phase transitions in macro-ABMs
13. Levinthal & March (1993) - Competency traps
14. Holling (1973) / Gunderson & Holling (2002) - Panarchy

### Supporting:
15. Schelling (1971) - Foundational ABM
16. Axtell (2001) - Zipf firm sizes
17. Tesfatsion (2002, 2006) - ACE methodology
18. Dawid et al. (2014) - Eurace@Unibi
19. Delli Gatti et al. (2008, 2011) - Emergent macroeconomics
20. Mellacher & Scheuer (2022) - Task-based automation ABM
21. Nakamura & Steinsson (2008) - Price stickiness
22. Shimer (2005) - Labor market flows
23. Piao et al. (2025) - AgentSociety / LLM agents

---

*Compiled March 2026. Sources verified via web search against Google Scholar, SSRN, RePEc, and publisher databases.*
