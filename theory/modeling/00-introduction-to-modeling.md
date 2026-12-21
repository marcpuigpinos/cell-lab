> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 00 — Introduction to modeling

This document opens the **modeling** block: the bridge between the biology of [../biology/](../biology/) and the code. The guiding philosophy is in the paper [Simulating is not always understanding (arXiv:2608.06998)](https://arxiv.org/abs/2608.06998): **minimal models, explicit hierarchies of complexity and parameters with biological meaning**. Not "more detail = better": every detail must be justified by biology and by data.

## What a model is (and is not)

| It is | It is not |
|---|---|
| A **deliberate simplification** that keeps the mechanisms we want to study | A faithful replica of everything |
| A **testable** object: it predicts and is compared with data/observations | Visual decoration |
| A **hierarchy**: simpler models inside more complex models | A jump from "empty cell" to "realistic simulator" |

Practical corollary: if a mechanism does not change the behavior we care about (e.g. the cytoskeleton for an energy budget), it is not modeled (we already have it written in [09-generic-cell.md](../biology/09-generic-cell.md), section "Design assumptions").

## The modeling cycle

1. **Observation**: something real biology does (the cell absorbs faster when there is more nutrient, with saturation).
2. **Mathematical hypothesis**: formulated as an equation (Monod kinetics).
3. **Simulation**: integrated numerically (Euler/RK4).
4. **Comparison**: contrasted with the expected/measured behavior (growth curves, limit cases).
5. **Adjustment/rejection**: parameters are tuned or the hypothesis is corrected.

This cycle is repeated per phase. No phase advances without closing the previous one (criteria in [plan.md](../../plan.md)).

![The modeling cycle: observe, hypothesize, simulate, compare and adjust](../images/M00-modeling-cycle.png)

## Types of model we will use

| Type | What it is | Where we use it |
|---|---|---|
| **ODE (differential equations)** | continuous variables changing over time; deterministic | Phase 1: one cell |
| **Mean-field model** | an ODE for the whole population (N cells) | Phase 2 |
| **Agent-based (ABM)** | each cell is an agent with its own state; the whole emerges from interactions | Phases 2–4 |
| **Cellular Potts / grid** | tissue physics: cells occupying cells of a grid and moving by energy minima | Phase 4 (optional, via CompuCell3D) |

Rule: **move up in type only when the previous one no longer explains the phenomenon**. An ODE of one cell cannot explain spatial competition; a Potts is not needed to understand the energy budget.

## Essential mathematical tools

- **Differential calculus**: rates of change $dX/dt$; slopes; equilibrium points.
- **ODEs and numerical methods**: explicit Euler (simple, unstable with large steps), RK4 (standard), `scipy.integrate.solve_ivp` (production).
- **Stochasticity**: random variables and distributions (Gaussian for mutations; Poisson for discrete events like divisions/deaths); noise → genetic drift (doc [08](../biology/08-mutation-and-variation.md)).
- **Sensitivity analysis**: how does the result change if I move a parameter by 10%? It is the first validation that a model is credible.

No advanced domain needed: with high school + numpy/scipy you can model everything in the plan.

## From biology to equations: a solved example

Let us take nutrient uptake (docs [03](../biology/03-membrane-and-transport.md) and [04](../biology/04-metabolism-and-energy.md)):

1. **Biological fact**: the cell absorbs nutrient at a rate that grows with the external concentration $S$ but **saturates** (transporters are finite).
2. **Candidate mathematical forms**: linear ($aS$, does not saturate), logistic in $S$ (makes no sense here), **Monod** $\mu(S) = \mu_{max}\frac{S}{K_s + S}$ (saturates at $\mu_{max}$, grows linearly for small $S$, has been measured experimentally since 1949).
3. **Choice**: Monod. $K_s$ = the concentration at which the rate is half the maximum → measurable ("affinity").
4. **Qualitative check**: $S \to 0 ⇒ \mu \to 0$; $S \to \infty ⇒ \mu \to \mu_{max}$; monotonically increasing. ✔

![Monod kinetics: the growth rate saturates as the resource increases](../images/M00-monod-kinetics.png)

The same pattern (fact → form → choice → check) is applied to every component of the model.

## Validation: the three levels

1. **Verification** (does the code do what the equation says?): tests with analytic cases (closed-form solutions), conservation of matter/energy.
2. **Validation** (does the equation describe the biology?): reproduce known behaviors (Monod curves, logistic growth, mutational load).
3. **Emergent-phenomenon verification** (does the full model do something interesting and explainable?): boom-bust cycles, adaptation by mutation…

A model that passes level 1 and fails level 3 usually has a *modeling* error, not a code error.

## Model documentation

Every parameter of the simulator will carry:

- its **biological meaning** (and the theory doc that justifies it),
- a **default value** + **plausible range**,
- a **source** (paper, data, or a declared "design assumption").

This separates "biological fact" from "our decision" and makes the project defensible.

## Next step

The next piece (Phase 1 of the [plan](../../plan.md)) is implementing the ODE model of one cell (Monod uptake + maintenance + growth + death) in Python and passing its 3 validations. The concrete equations are already sketched in [09-generic-cell.md](../biology/09-generic-cell.md).

## Recommended readings

- Gelens et al., *Simulating is not always understanding* — [arXiv:2608.06998](https://arxiv.org/abs/2608.06998)
- Uri Alon, *An Introduction to Systems Biology* (chs. 1–4: motifs and modeling) — the best bridge between biology ↔ mathematics
- [Monod equation](https://en.wikipedia.org/wiki/Monod_equation) · [Logistic function](https://en.wikipedia.org/wiki/Logistic_function) · [Runge–Kutta](https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods) · [Agent-based model](https://en.wikipedia.org/wiki/Agent-based_model)
- SciPy ODE tutorial: [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html)