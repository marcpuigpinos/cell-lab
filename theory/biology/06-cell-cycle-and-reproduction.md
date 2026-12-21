> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 06 — Cell cycle and reproduction

The cell **does not just grow and live**: it lives a cycle, copies its DNA and splits into two daughters. This document is the direct basis of the reproduction mechanics (Phases 2–3).

## The cell cycle

![The cell cycle as a ring of phases: interphase G1-S-G2 and M phase](../images/06-cell-cycle.png)

| Phase | What happens | Analog in the simulator |
|---|---|---|
| **G1** | The cell grows, builds proteins, decides whether to divide | accumulate biomass/energy up to a threshold |
| **S** | DNA replication (doubles the information) | copy the parameter vector θ |
| **G2** | Checks and preparation | "checkpoint": is there enough resource/energy? |
| **M** | Mitosis: condensed DNA separates into two | assign θ to each daughter |
| **Cytokinesis** | The membrane constricts: two daughter cells | split the biomass/energy between the two |

![Cytokinesis: the membrane constricts and the cell splits into two daughter cells](../images/06-cell-division.png)

## Checkpoints: the "yes, you may divide"

The cell has control points (e.g. the G1/S and G2/M *checkpoints*) that ask:

- Is the DNA intact? (if damaged, division stops to repair)
- Is there enough size/resources?
- Do the external signals allow it? (growth, contact…)

If something is missing → the cell **stops** (it stays put, or enters quiescence G0) or, if the damage is irreversible, it dies programmatically (doc 07).

**For the model:** division must be **conditional**: only if `energy > threshold` and (optionally) there is enough biomass. This naturally generates the "grow → divide → split" that produces population dynamics.

## Types of division

| | Prokaryote (binary fission) | Eukaryote (mitosis) |
|---|---|---|
| Complexity | minimal: the cell elongates and splits in two | spindle, condensation, chromosome separation… |
| Duration | ~20–60 min | ~8–24 h |

For the generic cell we will use the **abstract** version: "when the threshold is exceeded, it splits into two daughters that share the content". We will not simulate the spindle or chromosomes (they do not change the vital budget).

## Sharing between daughters

In real biology cytokinesis is usually **symmetric** (two nearly equal cells) but not exact; the distribution of organelles is approximately random (*stochasticity* phenomenon). This is valuable for the model: it introduces **noise** in inheritance in addition to point mutation.

## Immortality?

Somatic cells have a limit on divisions (telomeres shorten → *senescence*, the Hayflick limit of ~50 divisions). Germ and cancer cells dodge the limit. For the generic cell we will **not model senescence** at first; it is a candidate for a future parameter (max age → division limit).

## For the simulation

Reproduction rules of the generic cell:

1. **Division condition:** $E \ge E_{div}$ (and distributable biomass).
2. **Action:** create 2 daughters; share biomass and energy (symmetric + optional noise).
3. **Inheritance:** each daughter copies θ from the mother with mutation (doc 08): $\theta_{daughter} = \theta_{mother} + \varepsilon$.
4. **Cooldown:** it cannot divide again immediately (optional: minimum time between divisions).
5. **Optional failure:** if the split leaves a daughter below the minimum threshold → it dies (emergent infant mortality).

## Sources

- OpenStax *Biology 2e*, ch. "The Cell Cycle" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [The cell cycle](https://es.khanacademy.org/science/biology/cell-division)
- Alberts et al., *Molecular Biology of the Cell* (6th ed.), chapter "The Cell Cycle" — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)