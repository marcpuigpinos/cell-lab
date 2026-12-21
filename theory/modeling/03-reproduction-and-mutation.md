> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 03 — Reproduction and mutation

This document adds to the doc 01 cell the ability to **really divide** and to the doc 02 population the ability to **inherit with mutation**. It is Phase 3 of the [plan](../../plan.md): here the model starts to **evolve**, because the daughters are not exact clones of the mother.

## Real binary division

In doc 01 division was a point event (energy was redistributed and the state was reset). Now division is a **process with inheritance**:

1. When $E > E_{div}$, the cell splits into two daughters.
2. Each daughter receives **approximately half** of the state ($E$, and access to the medium).
3. Each daughter **inherits the parameters** $(\theta_i)$ of the mother — its "genotype" (decision T2 of doc [09](../biology/09-generic-cell.md): $\theta$ plays the role of the genome, without simulated bases or proteins).

Inheritance is what turns the simulation into an evolutionary system: traits that help survive are transmitted.

![Division with Gaussian mutation and genetic drift of one parameter](../images/M03-mutation-lineage.png)

## Stochastic mutation

Copying the parameters **is not perfect**. With probability $p_m$ per division and per parameter, the daughter receives a perturbation:

$$\theta_i' = \theta_i + \varepsilon, \qquad \varepsilon \sim \mathcal{N}(0, \sigma^2)$$

- $\varepsilon$: Gaussian noise with standard deviation $\sigma$ (the mutational "step size").
- $p_m$: how **often** divisions mutate (in real biology ~$10^{-8}$–$10^{-9}$ per base; we take it as a free parameter and study its effect).
- The perturbation can be harmful, neutral or beneficial depending on the environment — exactly as in reality (doc [08](../biology/08-mutation-and-variation.md)).

This is the same mechanism used by **artificial evolution**: vary the "descendants" slightly and let natural selection from the environment do the rest.

### Candidate mutable parameters

Not all parameters mutate, or not with the same ease. The natural candidates are the ones that affect **biological goodness** (fitness):

| Parameter | What it controls | trade-off |
|---|---|---|
| $\mu_{max}$ | Maximum growth rate | Fast eats a lot; in scarcity, it loses |
| $K_s$ | Affinity for the resource | Low $K_s$ = efficient with little; high = voracious |
| $E_{div}$ | Threshold to divide | Dividing early is risky; late, it misses opportunities |
| $W_{toxic}$ | Waste tolerance | High tolerance = more resistance, more cost |

**There is no explicit "fitness" variable**: the goodness of $\theta$ is decided by the environment (how many daughters you survive and divide into). That avoids biasing the model and makes adaptation **emerge**, not be programmed.

## The evolutionary trade-off

Mutation alone evolves nothing: **selection** is needed. And selection depends on the resource regime (doc 02):

- **Abundant resource** (high $D$, $S \gg K_s$): the **fast** cell wins (high $\mu_{max}$), because it can exploit the banquet before the slow ones.
- **Scarce resource** (low $D$, $S$ near 0): the **efficient** cell wins (low $K_s$), because it extracts the last nutrient.

Since the environment is not static (boom-bust of doc 02), the "best" strategy changes over time. A typical Phase 3 experiment is to change $D$ mid-simulation and measure whether the population **readapts**.

## Genetic drift and noise

In small populations, the frequency of a mutation also changes by **chance** (drift), not only by selection. Practical consequences:

1. **Average over many runs**: running the same simulation twice gives different results; a single curve proves nothing.
2. **Care with conclusions**: an adaptation may be drift, not selection. The protocol must compare against mutant and non-mutant populations.

## For the simulation

1. **Division mechanics**: when $E_{div}$ is exceeded, create two daughter agents with $E/2$ and inherited parameters; apply mutation with probability $p_m$ per parameter.
2. **Mutation**: for each $\theta_i$ of each daughter, with probability $p_m$, add $\varepsilon \sim \mathcal{N}(0, \sigma^2)$ (optional: truncate to biologically plausible ranges).
3. **Systematic experiment** (the phase's deliverable): sweep $p_m \in \{0^+, 10^{-4}, 10^{-2}, 10^{-1}\}$ and $\sigma$, measure mean live population and adaptability (improvement after an environment change). Plot: mutation rate vs. success.
4. **Advance criterion 3→4** (plan): mutation produces measurable adaptation (fitness improvement in at least one resource regime).

## Sources

- [Mutation](https://en.wikipedia.org/wiki/Mutation) and [mutation rate](https://en.wikipedia.org/wiki/Mutation).
- [Evolutionary algorithm](https://en.wikipedia.org/wiki/Evolutionary_algorithm) — mutation mechanics in silicon.
- [Fitness landscape](https://en.wikipedia.org/wiki/Fitness_landscape) — how to think about adaptation.
- [08-mutation-and-variation.md](../biology/08-mutation-and-variation.md) (biology of mutation and genetic drift).
- NetLogo Models Library — already implemented cellular-evolution models to compare: [ccl.northwestern.edu/netlogo](https://ccl.northwestern.edu/netlogo/models/).