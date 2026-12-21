> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 09 — The generic cell: synthesis and specification

This document unites the previous eight into **a single definition**: the cell we are going to simulate. It is the deliverable of Phase 0 of the [plan](../../plan.md) and the contract between biology and code.

## Summary of vital functions (docs 01–08)

| Function | Biology | Model |
|---|---|---|
| Feed | Membrane transport (doc 03) + metabolism (doc 04) | Nutrient uptake rate depending on the external concentration, with an ATP cost |
| Live | Anabolism/catabolism balance (doc 04) | Continuous energy budget: intake − maintenance − growth |
| Grow | Biomass accumulation in G1 (doc 06) | Biomass that grows with the energy surplus |
| Reproduce | Cell cycle + mitosis + cytokinesis (doc 06) | Division conditional on exceeding the energy threshold; 2 daughters |
| Inherit | Copying DNA (doc 05) | Copy of the parameter vector θ |
| Mutate | Replication errors (doc 08) | Gaussian perturbation with probability $p_m$ |
| Regulate | Homeostasis (doc 07) | Maintenance > growth priority; thresholds |
| Die | Apoptosis/necrosis (doc 07) | Death by starvation/toxin; recycling into the medium |

## States of the cell

Flow: **GROWS → DIVIDES → (daughters) GROWS**; from GROWS it falls into STARVING if the intake does not cover maintenance, and STARVING → DIES if energy stays below $E_{min}$. High waste ($W \ge W_{toxic}$) acts as stress that accelerates the fall toward death.

Possible states at any instant: **growing**, **starving** (spending reserves), **dividing** (point event), **dead**.

![State machine of the generic cell: grow, divide, starve or die](../images/09-generic-cell-states.png)

## State variables (what the cell "carries around")

| Variable | Meaning | Origin doc |
|---|---|---|
| $E$ — energy | available ATP (vital budget) | 04 |
| $B$ — biomass | structural mass; grows and is shared at division | 02, 06 |
| $\theta$ — genome | vector of heritable parameters: $\mu_{max}$, $K_s$, $Y$, $E_{div}$, $W_{toxic}$ | 05, 08 |
| age / nº divisions | (optional) for future senescence | 06 |

## Environment variables (shared)

| Variable | Meaning |
|---|---|
| $S$ — nutrient | resource in the medium; the cell absorbs and consumes it |
| $W$ — waste | metabolic byproduct; it accumulates and is toxic |

## Formal specification (pseudo-code)

```text
for each cell at each time step dt:
  1. ABSORB:        intake = V_max · S/(K_s + S) · dt        (Monod, docs 03/04)
                      if intake > S: limit to S              (do not absorb more resource than exists)
                    S -= intake                              (the medium loses the absorbed resource)
                    E += intake · Y_E/S                      (energy yield, doc 04)
                    W += intake · Y_W/S                      (waste, doc 04)
  2. MAINTENANCE:   E -= m · B · dt                          (basal cost, docs 04/07)
  3. GROW:          if E > safety_threshold:
                      d = min(surplus · Y_B/S, free_space)   (Y_B/S: resource converted into biomass)
                      B += d;  E -= d · Y_B/E                (building biomass costs energy)
  4. DIVIDE:        if E ≥ E_div and B ≥ B_min:
                      split E and B between 2 daughters (+ optional noise)
                      θ_daughter = θ + perturbation(p_m, σ)  (doc 08)
                      the daughters enter the "growing" state
  5. DIE:           if E < E_min sustained or W ≥ W_toxic:
                      apoptosis → biomass returns to the medium
                      (necrosis → biomass returns as extra waste)  (doc 07)
```

Notation (avoids reused symbols): $V_{max}$ = maximum **absorption** rate per cell (different from $\mu_{max}$, the plan's maximum growth rate); $Y_{E/S}$, $Y_{W/S}$, $Y_{B/S}$ = yields of energy, waste and biomass with respect to the resource; $Y_{B/E}$ = energy cost of biomass. The plan uses $\mu(S)$ as the **specific** rate (per unit of mass); here the pseudo-code is per individual cell, which is why it uses $V_{max}$. When writing the Phase 1 ODE you must unify: $\mu(S)$ multiplying the biomass, not the whole cell.

Notes:

- Maintenance has priority: with low energy, the cell eats its own biomass (autophagy, doc 07) before dying.
- Here maintenance is $m \cdot B$ (proportional to biomass, as doc 04 requires). In the plan's minimal Phase 1 model, which does not yet include $B$ explicitly, it is approximated as $m \cdot E$.
- Division is **not** guaranteed: it requires a threshold and biomass; hence emergent infant mortality.
- There is no explicit "fitness": the goodness of $\theta$ is decided by the environment (doc 08).

## Design assumptions (what we deliberately ignore)

| Simplification | Justification |
|---|---|
| No explicit oxygen | all metabolism is "aerobic"; O₂ is folded into the resource S |
| No simulated DNA/bases | θ plays the role of the genotype (decision T2, doc 05) |
| No mitochondria organelle by organelle | mitochondria are just the aggregated "ATP factory" |
| No senescence | division limit disabled at first |
| No sexual reproduction | asexual + mutation: minimal model (doc 08) |
| Continuous without physical units | relative relations, not micrometers |

## Open questions (to decide when modeling)

1. Is the environment a well-mixed *tank* (Phase 2) or a spatial grid (Phase 4)? → it affects where the waste "arrives".
2. Stochastic noise in uptake and splitting (probabilistic) or deterministic (ODE)? → start deterministic, add noise in Phase 3.
3. Fixed or adaptive time step $dt$? → fixed and small at first.

## Sources

- Synthesis of docs 01–08 (same sources cited there).
- CompuCell3D tutorials (cell division / chemotaxis): reference model of the same concept already implemented — [compucell3d.org](https://compucell3d.org/)