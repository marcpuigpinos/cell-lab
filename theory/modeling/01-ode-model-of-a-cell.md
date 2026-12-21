> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 01 — The ODE model of a cell

This document translates the generic-cell specification ([09-generic-cell.md](../biology/09-generic-cell.md)) into equations and is the mathematical basis of Phase 1 of the [plan](../../plan.md): **a single cell, three state variables, no space**. It is the minimum viable model: if something fails here, nothing complex (population, mutation, tissues) stands.

## The state variables

The cell is summarized in three continuous quantities that change over time:

| Variable | Meaning | Biological inspiration |
|---|---|---|
| $E$ | Available energy (ATP "battery") | Doc [04](../biology/04-metabolism-and-energy.md): ATP is the energy currency |
| $S$ | Resource (nutrient) in the medium that the cell absorbs | Doc [03](../biology/03-membrane-and-transport.md): intake by transport |
| $W$ | Waste accumulated in the medium | Doc [07](../biology/07-homeostasis-and-cell-death.md): toxicity limits life |

Everything is **dimensionless**: we work with relative quantities (arbitrary units), not micrograms or micrometers. That lets the parameters be compared with each other ($Y_{E/S}$ is a fraction, $K_s$ is on the same scale as $S$) without tying ourselves to physical units we are not going to measure.

## The equations

### 1. Uptake: Monod kinetics

The cell absorbs resource at a rate that grows with $S$ but **saturates** (the membrane transporters are finite, doc 03). The canonical form is the Monod equation:

$$\mu(S) = \mu_{max}\,\frac{S}{K_s + S}$$

- $S \to 0$: $\mu \to 0$ (no food, no growth).
- $S \to \infty$: $\mu \to \mu_{max}$ (saturation).
- $S = K_s$: $\mu = \mu_{max}/2$ (definition of $K_s$: "affinity" for the resource).

![Monod kinetics saturates](../images/M00-monod-kinetics.png)

### 2. Energy balance

Energy changes by **what is assimilated minus what is spent**:

$$\frac{dE}{dt} = \underbrace{Y_{E/S}\,\mu(S)\,E}_{\text{assimilation}} \;-\; \underbrace{m\,E}_{\text{maintenance}}$$

- $Y_{E/S}$: energy retained per unit of consumed resource (a fraction; in real aerobic metabolism ~0.3–0.35, doc 04).
- $m$: basal maintenance cost (surviving without growing: repairing, keeping gradients).
- Phase 1 has no explicit biomass, so maintenance is approximated as $m\,E$; doc 09 specifies that the correct form once biomass $B$ exists is $m\,B$.

### 3. Resource consumption

What the cell assimilates comes from the medium. Resource is consumed proportionally to the metabolic flux, coupled through the stoichiometric relation $1/Y_{E/S}$:

$$\frac{dS}{dt} = -\,\frac{1}{Y_{E/S}}\,\mu(S)\,E$$

This equation **closes the system**: without it the "depleted resource" case is not formulable (it was the gap we fixed in the plan audit).

### 4. Waste proportional to consumption

Per unit of consumed resource, waste is generated ($Y_{W/S}$ waste per unit of resource) and the medium removes/dilutes it at rate $\delta$:

$$\frac{dW}{dt} = \underbrace{\frac{Y_{W/S}}{Y_{E/S}}\,\mu(S)\,E}_{\text{production}} \;-\; \underbrace{\delta\,W}_{\text{removal}}$$

### The complete system

$$\begin{aligned}
\frac{dE}{dt} &= Y_{E/S}\,\mu(S)\,E - m\,E \\
\frac{dS}{dt} &= -\,\frac{1}{Y_{E/S}}\,\mu(S)\,E \\
\frac{dW}{dt} &= \frac{Y_{W/S}}{Y_{E/S}}\,\mu(S)\,E - \delta\,W \\
\mu(S) &= \mu_{max}\,\frac{S}{K_s + S}
\end{aligned}$$

Three state variables ($E$, $S$, $W$), a single nonlinear coupling (Monod) and six parameters. **Nothing more**: anything added later must be justified with biology or data (the modeling cycle of doc [00](00-introduction-to-modeling.md)).

![One-cell ODE system: flows between medium, energy and waste](../images/M01-ode-system.png)

## Events: division and death

The ODEs describe the continuous drift; the generic cell also has **discrete transitions** (state machine of doc 09):

- **Division**: if $E > E_{div}$, the cell divides. In Phase 1 division is a **point event**: energy is redistributed and the state is reset; the real division with emerging daughters (and their inherited parameters) comes in Phase 3.
- **Death by starvation**: if $E < E_{min}$, the cell dies (it cannot pay maintenance).
- **Death by toxicity**: if $W > W_{toxic}$, the medium's waste kills it before hunger does.

These rules are implemented as checks after each integration step (not as part of the ODEs), because they are state changes, not continuous rates.

## The parameters (table required by doc 00)

Default values and plausible ranges (dimensionless; `→` = pending calibration):

| Parameter | Meaning | Default | Range | Source |
|---|---|---|---|---|
| $\mu_{max}$ | Maximum growth rate | 1.0 | (0, 5] | Design assumption |
| $K_s$ | Concentration at which $\mu$ is half the maximum | 0.5 | (0, 5] | Monod 1949 (concept) |
| $Y_{E/S}$ | Energy retained per resource | 0.35 | (0, 1] | Aerobic efficiency ~30–35% (doc 04) |
| $Y_{W/S}$ | Waste generated per resource | 1.0 | (0, 2] | Design assumption |
| $m$ | Basal maintenance | 0.05 | [0, 1] | Doc 04; value = assumption |
| $\delta$ | Waste removal | 0.02 | [0, 1] | Design assumption |
| $E_{div}$ | Division threshold | 2.0 | > $E_{min}$ | Doc 06; value = assumption |
| $E_{min}$ | Starvation death threshold | 0.05 | (0, 1) | Doc 07; value = assumption |
| $W_{toxic}$ | Toxicity threshold | → | → | Doc 07; candidate mutable (Phase 3) |
| $S_0$, $W_0$ | Initial medium conditions | 5.0, 0.0 | ≥ 0 | Experimental |

Documenting every parameter with its source separates **biological fact** from **our decision** — that is what makes the model defensible.

## Expected dynamics (before simulating)

The regimes the simulation must reproduce can be predicted analytically (Phase 1 validation):

1. **Unlimited resource** ($S \gg K_s$): $\mu \approx \mu_{max}$, then $dE/dt \approx (\mu_{max}Y_{E/S} - m)E$ → **exponential growth** up to the division threshold.
2. **Depleted resource** ($S \to 0$): assimilation → 0 and maintenance drains $E$ → **energy decline and death by starvation** (with $S$ small but not zero, the system tends to a no-growth equilibrium).
3. **Accumulated waste**: with small $\delta$, $W$ grows until it kills by toxicity **before** hunger if $W_{toxic}$ is low → test case with abundant $S$ and tiny $\delta$.

If the simulation does not reproduce these three behaviors with the table defaults, the error is in the model or in the code (verification at the three levels of doc 00).

## Numerical integration

The ODEs have no general closed-form solution (Monod makes them nonlinear), so they are integrated numerically:

- **Explicit Euler**: $X_{t+dt} = X_t + f(X_t)\,dt$ — ideal for learning, but becomes unstable with large $dt$ (especially with Monod when $\mu_{max}$ is high).
- **RK4**: the standard; 4 derivative evaluations per step, high accuracy with moderate $dt$.
- **`scipy.integrate.solve_ivp`**: production; adaptive method (RK45 by default) and event handling (perfect for discrete division/death).

Practical rule from doc 00: **verify against analytical solutions** when they exist (e.g. with $S$ fixed, $E$ decays exponentially at rate $m$; with large $S$ and $W$ ignored, $E$ grows exponentially) and run a conservation test: what leaves $S$ must enter $E$ (minus maintenance) and $W$ (minus removal).

## For the simulation

1. **State**: the cell's data structure = $(E, S, W)$ + thresholds $E_{div}$/$E_{min}$/$W_{toxic}$ + parameters $\theta$.
2. **Integrator**: start with Euler + small $dt$ to understand, migrate to `solve_ivp` with events for division/death.
3. **Mandatory tests** (the 3 Phase 1 validations): exponential growth with unlimited resource; death by starvation with depleted resource; death by toxicity with high waste.
4. **Next steps of the plan**: Phase 2 scales this to a population $N$ + shared resource (doc [02](02-population-and-environment.md)); Phase 3 adds real division and mutation (doc [03](03-reproduction-and-mutation.md)).

## Sources

- Monod, J. (1949). *The growth of bacterial cultures*. Annual Review of Microbiology 3 — the origin of saturation kinetics; description in [Wikipedia: Monod equation](https://en.wikipedia.org/wiki/Monod_equation).
- [00 — Introduction to modeling](00-introduction-to-modeling.md) (modeling cycle, three-level validation, parameter documentation).
- [09-generic-cell.md](../biology/09-generic-cell.md) (specification and pseudo-code of the generic cell).
- SciPy: [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html).
- Gelens et al., *Simulating is not always understanding* — [arXiv:2608.06998](https://arxiv.org/abs/2608.06998) (minimal models and hierarchies).