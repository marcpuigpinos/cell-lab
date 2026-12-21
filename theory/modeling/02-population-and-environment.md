> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 02 — Population and environment

This document scales the one-cell model (doc [01](01-ode-model-of-a-cell.md)) to **N cells competing for a shared resource**, with global waste. It is Phase 2 of the [plan](../../plan.md): the first model that produces **emergent phenomena** (boom-bust, competition) that are not written in any individual equation.

## From one cell to a population

The generic cell of doc 01 has state $(E, S, W)$. In a population we move to two levels:

- **Individual**: each cell keeps its state $(E_i, S, W)$ — direct inheritance from doc 01 (this is what makes the model an **agent-based model**: each agent carries its own history).
- **Environment**: resource $S$ and waste $W$ are now **global** (shared), because in a well-mixed medium all cells "drink from the same glass".

Two ways to scale, depending on what we want to study:

| Approach | What it is | When to use it |
|---|---|---|
| **Mean-field model** | a single ODE for the whole population $N$ | Understand global dynamics without the cost of $N$ agents |
| **Agent-based (ABM)** | $N$ individual cells + global medium | Heterogeneous competition, spatial effects, inheritance |

The plan starts with the mean-field model (easier to validate analytically) and migrates to ABM when heterogeneity is needed.

## Logistic growth

Without constraints, the population would grow exponentially (like $E$ in doc 01). But the medium has a **carrying capacity** $K_{car}$: the maximum number of cells it can sustain. The term that brakes growth is $(1 - N/K_{car})$:

$$\frac{dN}{dt} = \mu(S)\left(1 - \frac{N}{K_{car}}\right)N - \mu_{death}(W)\,N$$

- $\mu(S)$: Monod's specific growth rate (doc 01) — depends on the resource.
- $(1 - N/K_{car})$: crowding brake; when $N \to K_{car}$, growth → 0.
- $\mu_{death}(W)$: waste-dependent mortality (medium toxin).

![Population and chemostat: reactor, fresh resource and logistic parabola](../images/M02-chemostat.png)

### The logistic parabola

The factor $(1 - N/K_{car})N$ is a parabola in $N$ with zeros at $N=0$ and $N=K_{car}$. Its equilibrium points reveal the system's stability:

- $N = 0$: **unstable** equilibrium (an introduced cell grows).
- $N = K_{car}$: **stable** equilibrium (the population settles at the carrying capacity).

Understanding these equilibria before simulating is the cheapest way to detect errors (level 1 of validation in doc 00).

## The chemostat: resource in constant flow

If we left the resource fixed, it would be depleted and the population would collapse. A **chemostat** is a reactor where fresh resource enters and the mixture (with cells and waste) leaves at the same rate:

$$S' = D\,(S_{in} - S) - \frac{1}{Y_{E/S}}\,\mu(S)\,N$$

- $D$: **dilution rate** (how fast the medium is renewed).
- $S_{in}$: resource concentration **at the inlet** (fresh nutrient).
- The term $-\frac{1}{Y_{E/S}}\mu(S)N$: consumption by the whole population.

The term $D(S_{in} - S)$ is a **supply/replenishment**: it pulls $S$ toward $S_{in}$. If $D$ is high, the resource never runs short (rich medium); if $D$ is low, the resource is scarce and the population is regulated by hunger. $D$ is therefore **the knob with which we control the richness of the environment** — the key experimental variable of Phase 2.

## Expected emergent phenomena

This is the goal of the phase: behavior that is not in any isolated equation must appear.

1. **Boom-bust**: with a resource that runs out, the population first grows (boom by resource), then consumes and accumulates waste, and collapses (bust by starvation/toxicity). The cycle repeats if the reactor replenishes resource.
2. **Competition**: if cells have different $\theta$ (different $\mu_{max}$ or $K_s$), with scarce resource the most **efficient** one wins (low $K_s$); with abundant resource, the fastest one (high $\mu_{max}$). This is the evolutionary trade-off doc 03 will talk about.
3. **Founder effect**: a small population is vulnerable to random variation (drift); running the same simulation twice gives different results → average over many runs.

## For the simulation

1. **Architecture**: class `Cell` (state $(E, S, W)$ + $\theta$, inherited from doc 01) + environment with global $S$, $W$ and dilution rate $D$.
2. **Two implementations**: first the mean-field model (ODE of $N$) to validate against the logistic parabola and the equilibria; then the ABM with $N$ real agents.
3. **Experimental knob**: sweep $D$ (medium richness) and observe the regime: collapse, boom-bust or equilibrium at $K_{car}$.
4. **Advance criterion 2→3** (plan): the population shows stable dynamics or cycles explainable with the model. If the cycles are inexplicable, a term is missing.

## Sources

- [Logistic function](https://en.wikipedia.org/wiki/Logistic_function) — carrying capacity and sigmoid shape.
- [Chemostat](https://en.wikipedia.org/wiki/Chemostat) — the constant-flow resource reactor.
- [Agent-based model](https://en.wikipedia.org/wiki/Agent-based_model) — the "$N$ agents + medium" paradigm.
- [01-ode-model-of-a-cell.md](01-ode-model-of-a-cell.md) (individual state and Monod kinetics).