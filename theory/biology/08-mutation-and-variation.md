> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 08 — Mutation and variation

Perfect reproduction would give static clones. The **imperfection of copying** is the engine of evolution: without mutation there is no adaptation, and without variation there is no selection to observe. This document is the conceptual basis of Phase 3.

## Origin of mutations

1. **Replication errors**: DNA polymerase (the enzyme that copies DNA) makes errors in ~1 of every 10⁵ bases; with its *proofreading* mechanisms and the cell's repair systems, the final rate drops to ~1 error per 10⁹–10¹⁰ bases in humans. Bacteria replicate every ~20 min: although their per-base rate is similar, they accumulate thousands of copies a day and variation spreads very fast through the population.
2. **Environmental damage**: UV radiation, X-rays, chemicals (mutagens) → breaks or chemical changes in bases.
3. **Repair errors**: failed attempts to fix DNA can fix the change in place.

Types of mutation at sequence level: substitution (base change), insertion/deletion (add/remove), duplications… For us the type does not matter: **what matters is the effect on the parameter it encodes**.

## Mutation ≠ evolution

- **Mutation**: a local, random event, in one cell. It creates variation.
- **Evolution (by natural selection)**: a population process. The existing variation is filtered by the environment: the parameters that work better reproduce more → they become frequent.

Mutation is **random with respect to need**: the cell does not mutate "because it lacks resource". Adaptation arises *afterwards*, because whoever mutated toward better yields more. This is the most important emergent property of the simulator: **it must show adaptation without having programmed it** (we only program chance + differential survival).

## Mutation rate: the key number

It is a **trade-off**:

- Very high rate → too many harmful mutations ("mutational load"): most daughters are worse than the mother; the population can collapse.
- Very low rate → almost no variation: the population cannot adapt to environmental changes; stagnation.

Naturally there is an optimal rate that depends on the environment (changing environments favor more variation). In humans the per-division rate is on the order of 10⁻⁸–10⁻⁹ per base; in RNA viruses, up to 10⁻⁴. **We will choose $p_m$ as a free parameter** and study its effect (that is the Phase 3 experiment).

![Mutation as a Gaussian perturbation of the parameters and the p_m-rate trade-off](../images/08-gaussian-mutation.png)

## Genetic drift

In small populations, the frequency of a mutation also changes by **chance** (drift), not only by selection. Practical effect: running the simulation twice with the same $p_m$ gives different results → **you must average over many runs** (key concept for validating the Phase 3 experiments).

## Mutation vs. sexual reproduction

Sexual eukaryotic cells recombine DNA from two parents (even more variation). Bacteria divide asexually (clones + mutation). For the generic cell we will use **asexual reproduction + mutation**: it is the minimal model and the one simulated in most artificial-evolution work. Sexual reproduction is left as a future extension.

## For the simulation

1. **Mechanics:** at each division, for each daughter parameter $\theta_i$, with probability $p_m$ a perturbation is applied:
   $$\theta_i' = \theta_i + \varepsilon, \quad \varepsilon \sim \mathcal{N}(0, \sigma^2)$$
   (optional: truncate θ' to biologically plausible ranges, e.g. efficiency ∈ [0, 1]).
2. **Candidate mutable parameters:** $\mu_{max}$ (max growth rate), $K_s$ (affinity for the resource), $Y$ (yield), $E_{div}$ (division threshold), waste tolerance $W_{toxic}$.
3. **Derived fitness:** no explicit "fitness" variable; the survival and reproduction resulting from $\theta$ in the environment are the fitness measure.
4. **Experimental protocol:** sweep $p_m \in \{0^+, 10^{-4}, 10^{-2}, 10^{-1}\}$ and measure mean live population, adaptability (yield improvement after an environment change) and variance between runs.

## Sources

- OpenStax *Biology 2e*, ch. "Mutations" and ch. "Descent with Modification" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Mutations](https://es.khanacademy.org/science/biology/heritability)
- Futuyma & Kirkpatrick, *Evolution* (mutation and population chapter) — standard textbook