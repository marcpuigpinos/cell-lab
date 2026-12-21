> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Plan: Cell processes simulator

Goal: build software that simulates living cells — feeding, metabolism, waste, reproduction and mutation — starting from a **generic cell** (whose only function is to "live") and later specializing it for different cell types (muscle, neuron, etc.).

Approach: **from simple to complex**, validating each phase before adding details (see [Simulating is not always understanding, arXiv:2608.06998](https://arxiv.org/abs/2608.06998), which argues for minimal models with explicit hierarchies of complexity).

---

## Phase 0 — Theoretical foundations (biology of the generic cell)

**Goal:** document the minimum biology needed as a *specification* for the software, without requiring prior biology knowledge.

### What to study
- **Structure and function of the eukaryotic cell**: membrane, cytoplasm, nucleus, mitochondria, ribosomes, lysosomes.
- **Metabolism**: glycolysis, cellular respiration, ATP as the "energy currency".
- **Homeostasis**: how the cell regulates its internal medium.
- **Cell cycle and mitosis**: phases (G1, S, G2, M), DNA replication, binary division.
- **Mutation and variation**: DNA replication errors, point mutation, heritable variation.

### Readings
- **Alberts et al., _Molecular Biology of the Cell_** (6th ed.: ch. 1 "Cells", ch. 2 "Chemical Components of Cells", ch. 11 membrane transport, chs. 5–6 DNA, the cell-cycle chapter). It is the reference book; the first two chapters are accessible without a biomedical background. Available on NCBI Bookshelf: [https://www.ncbi.nlm.nih.gov/books/NBK21054/](https://www.ncbi.nlm.nih.gov/books/NBK21054/)
- **OpenStax Biology 2e** (free textbook; a Spanish edition, *Biología 2e*, also exists): the cell block is in "The Cell" and the transport block in "Structure and Function of Plasma Membranes". We link the book's cover (deep per-chapter links change frequently): [https://openstax.org/details/books/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Unit: Cell biology](https://en.khanacademy.org/science/biology/structure-of-a-cell) — good for a first visual pass.
- Quick-reference concepts (Wikipedia, with sources): [Cell](https://en.wikipedia.org/wiki/Cell_(biology)), [Mitosis](https://en.wikipedia.org/wiki/Mitosis), [Metabolism](https://en.wikipedia.org/wiki/Metabolism), [ATP](https://en.wikipedia.org/wiki/Adenosine_triphosphate), [Mutation (biology)](https://en.wikipedia.org/wiki/Mutation).

### Deliverable
A **functional specification** (document or table in this repo) with:

| Element | Description |
|---|---|
| Cell state | energy (ATP), biomass/mass, age, genome (parameters), type |
| Inputs | nutrient from the medium, available space |
| Outputs | waste to the medium, daughter cells (division), dead cells |
| Transitions | grow, divide, differentiate, die (apoptosis/necrosis) |
| Death conditions | energy < threshold, waste toxicity > threshold |

---

## Phase 1 — Mathematical model of ONE cell

**Goal:** simulate in Python (numpy + matplotlib) the energy life cycle of a single cell using ODEs.

### Model
State variables: energy `E`, available resource `S`, waste `W`.

Yield notation (to avoid reusing symbols): $Y_{E/S}$ = energy retained per unit of resource consumed; $Y_{W/S}$ = waste generated per unit of resource consumed. Resource consumption is coupled to uptake through the stoichiometric relation $1/Y_{E/S}$.

- **Monod kinetics** — resource-dependent specific growth rate (Monod, 1949, *Ann. Inst. Pasteur*; description on [Wikipedia: Monod equation](https://en.wikipedia.org/wiki/Monod_equation)):

  $$\mu(S) = \mu_{max}\,\frac{S}{K_s + S}$$

- **Energy balance:**

  $$\frac{dE}{dt} = \underbrace{Y_{E/S}\,\mu(S)\,E}_{\text{assimilation}} - \underbrace{m\,E}_{\text{maintenance}}$$

  where $m$ = basal expenditure. (Phase 1 has no explicit biomass, so maintenance is approximated as $m\,E$; once $B$ exists, the correct form is $m\,B$ — see [09-generic-cell.md](theory/biology/09-generic-cell.md).)

- **Resource consumption** (equation closing the system; without it the "resource exhausted" case cannot be formulated):

  $$\frac{dS}{dt} = -\,\frac{1}{Y_{E/S}}\,\mu(S)\,E$$

- **Waste proportional to consumption:**

  $$\frac{dW}{dt} = \underbrace{\frac{Y_{W/S}}{Y_{E/S}}\,\mu(S)\,E}_{\text{production}} - \underbrace{\delta\,W}_{\text{removal/dilution}}$$

  ($\delta$ = waste removal/dilution. Equivalent to $-\,Y_{W/S}\,dS/dt - \delta W$, but written in terms of metabolic flux so it does not depend on the drift of $S$.)

- **Division:** if $E > E_{div}$, the cell divides. In Phase 1 this is modeled as a **point event** (the cell splits its energy and resets its state); true division with emergent daughters arrives in Phases 2–3.
- **Death:** if $E < E_{min}$ or $W > W_{toxic}$ (waste toxicity threshold).

### Model parameters (template required by theory/modeling/00)

**Dimensionless relative** ranges (there are no absolute physical units, see doc 01). `→` = to be calibrated during implementation.

| Parameter | Biological meaning | Default value | Plausible range | Source |
|---|---|---|---|---|
| $\mu_{max}$ | Maximum metabolic growth rate | 1.0 | (0, 5] | Design assumption (relative scale) |
| $K_s$ | Affinity for the resource ($\mu=\mu_{max}/2$ at $S=K_s$) | 0.5 | (0, 5] | Monod 1949 (concept); value = assumption |
| $Y_{E/S}$ | Energy retained per resource consumed | 0.35 | (0, 1] | Aerobic efficiency ~30–35% (doc 04) |
| $Y_{W/S}$ | Waste generated per resource consumed | 1.0 | (0, 2] | Design assumption ($CO_2$ per glucose) |
| $m$ | Basal maintenance expenditure | 0.05 | [0, 1] | Doc 04; value = assumption |
| $\delta$ | Waste removal/dilution | 0.02 | [0, 1] | Design assumption |
| $E_{div}$ | Division threshold | 2.0 | > $E_{min}$ | Doc 06; value = assumption |
| $E_{min}$ | Starvation death threshold | 0.05 | (0, 1) | Doc 07; value = assumption |
| $W_{toxic}$ | Toxicity threshold | → | → | Doc 07/08; mutation candidate |
| $S_0$, $W_0$ | Initial medium conditions | 5.0, 0.0 | ≥ 0 | Experimental |

### Readings
- **Monod equation**: https://en.wikipedia.org/wiki/Monod_equation
- **Differential equations and the Euler/RK4 method**: any introductory text; e.g. [Wikipedia: Runge–Kutta methods](https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods). In Python: `scipy.integrate.solve_ivp`.
- **Logistic growth** (growth with a limited carrying capacity): https://en.wikipedia.org/wiki/Logistic_function — basis of the phase 2 population growth.

### Validation
1. Unlimited resource → exponential growth up to the division threshold.
2. Resource exhausted → energy decline and death.
3. Very high waste → death from toxicity before starvation.

---

## Phase 2 — Population and environment (agent model)

**Goal:** scale from 1 to N cells competing for a shared resource, with global waste (medium contamination).

### Model
- **Logistic growth** of the population $N$ with a Monod-dependent rate, slowed by the carrying capacity $K_{car}$ and waste-dependent mortality:

  $$\frac{dN}{dt} = \mu(S)\left(1 - \frac{N}{K_{car}}\right)N - \mu_{death}(W)\,N$$

- Resource with supply/replacement (chemostat-type): $S' = D(S_{in} - S) - \frac{1}{Y_{E/S}}\mu(S)N$.
- **Agent-based:** each cell is an agent with its own state (inherited from phase 1); the medium is a global table. Spatial alternative: discretized 2D grid.

### Readings
- **Agent-based model**: https://en.wikipedia.org/wiki/Agent-based_model
- **Carrying capacity** (notation: $K_{car}$ = population carrying capacity; $K_s$ = Monod constant; never use bare $K$): https://en.wikipedia.org/wiki/Logistic_function
- **Lotka-Volterra model / chemostat:** https://en.wikipedia.org/wiki/Chemostat
- **CompuCell3D** — open-source framework (C++/Python) for multicellular agent-based models built on the **Cellular Potts Model**; designed for non-experts and with tutorials included (one of them is literally "a cell that eats and divides"): [https://compucell3d.org/](https://compucell3d.org/) · [GitHub](https://github.com/CompuCell3D/CompuCell3D)
- **Cellular Potts Model** (tissue physics, for phase 4): [https://en.wikipedia.org/wiki/Cellular_Potts_model](https://en.wikipedia.org/wiki/Cellular_Potts_model) · Glazier & Graner, *Simulation of the differential adhesion driven rearrangement of biological cells*, Phys. Rev. E 47, 2128 (1993): https://journals.aps.org/pre/abstract/10.1103/PhysRevE.47.2128
- **A novel scalable high performance diffusion solver for multiscale cell simulations** (arXiv:2602.05017) — to understand the state of the art and why you should NOT start here: https://arxiv.org/abs/2602.05017

### Deliverable
Simulation with emerging phenomena: boom-bust cycles (boom due to resource, collapse due to waste/depletion), competition, founder effect.

---

## Phase 3 — Reproduction and mutation

**Goal:** true division with resource sharing and **stochastic mutation of parameters**.

### Model
- **Binary division:** upon exceeding $E_{div}$, the daughter cell inherits a perturbation of the mother's parameters $(\theta_i)$.
- **Mutation** with probability $p_m$ per division and per parameter:

  $$\theta_i' = \theta_i + \varepsilon, \qquad \varepsilon \sim \mathcal{N}(0, \sigma^2)$$

- Typical mutable parameters: $\mu_{max}$ (metabolic efficiency), $K_s$ (affinity for the resource), division threshold, waste tolerance, size.
- **Evolutionary trade-off:** with abundant resource, the "fast" cell wins; with scarce resource, the "efficient" one. Mutation makes adaptation/drift observable.

### Readings
- **Mutation / mutation rate**: https://en.wikipedia.org/wiki/Mutation
- **Evolutionary algorithms (for inspiration in the mechanics):** https://en.wikipedia.org/wiki/Evolutionary_algorithm
- **Fitness landscape / adaptation:** https://en.wikipedia.org/wiki/Fitness_landscape
- NetLogo Models Library — dozens of cell evolution and population models already implemented and documented, ideal for comparison: https://ccl.northwestern.edu/netlogo/models/ (search "artificial life", "mutation")

### Deliverable
Systematic experiment: vary $p_m$ and $\sigma$, measure AVERAGE survival and population adaptability. Plots of mutation rate vs. success.

---

## Phase 4 — Space, tissues and cell specialization

**Goal:** go from a well-mixed population to a spatial environment (2D grid or Potts), and define cell "types" as parameter sets with **trade-offs**.

### Model
- **Space:** each cell occupies grid cells; nutrient and waste diffuse (heat-equation / Fick-type diffusion).
- **Specialization:** each cell type = a parameter profile:

  | Type | Simulated profile |
  |---|---|
  | Generic (balanced) | default values |
  | "Muscular" | high energy demand, high waste tolerance (e.g. lactate) |
  | "Neuron" | high investment in signaling, no division |
  | "Epithelial" | rapid division, high resource dependence |

- Specialization is implemented as **restrictions on the mutable parameter space** (a specialized cell cannot mutate toward another profile without a viability cost).

### Readings
- **Diffusion equation:** https://en.wikipedia.org/wiki/Diffusion_equation
- **Cellular Potts Models** (see Phase 2) — the recommended route if you want tissue realism without writing the physics from scratch.
- **Histology / cell types** (OpenStax *Anatomy and Physiology*, free): https://openstax.org/details/books/anatomy-and-physiology-2e
- **Differentiation (cellular differentiation):** https://en.wikipedia.org/wiki/Cellular_differentiation
- **E-Cell Project** (e-cell.org) — historical reference in whole-cell simulation; useful as a cross-reference list of how others decompose cell functions into simulatable entities.
- **PhysiML / CellML — standard markup language for cell models:** https://en.wikipedia.org/wiki/CellML — if in the future you want to interoperate with published biological models (BioModels: https://www.ebi.ac.uk/biomodels/).

### Deliverable
Spatial simulation where different cell lineages compete/colonize the terrain, with optional differentiation (a generic cell can "specialize" by changing its profile at the cost of division speed).

---

## Cross-cutting technical decisions

| Decision | Recommendation | Rationale |
|---|---|---|
| Language | **Python** (numpy/matplotlib; scipy for ODEs; optionally Pygame or Plotly/dash for visualization) | Scientific ecosystem; CompuCell3D is also scripted in Python |
| Validation | Tests per invariant (conservation of energy/matter, edge cases) + comparison against analytical solutions (Monod, logistic) | Detect modeling errors, not just code errors |
| Reproducibility | Git from day 1 (repository initialized at the project root; the GitHub remote is pending) | The model evolves phase by phase; history is useful |
| Documentation | Papers and parameters with cited source in the code itself | The project is semi-experimental: separate "biological fact" from "design assumption" |

## Phase advance criteria

- **0 → 1:** generic cell specification reviewed and agreed upon.
- **1 → 2:** all 3 phase 1 validations pass without ad-hoc tweaks.
- **2 → 3:** the population shows stable dynamics or cycles explainable by the model.
- **3 → 4:** mutation produces measurable adaptation (fitness improvement in at least one resource regime).
- **4 (final):** specialized cell types with visibly distinct and stable behaviors.