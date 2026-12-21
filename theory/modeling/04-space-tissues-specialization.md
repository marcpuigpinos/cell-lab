> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 04 — Space, tissues and specialization

This document makes the plan's final jump: from a well-mixed population (doc 02) to a **spatial environment** with diffusion of resource and waste, and from identical cells to **cell types** with parameter profiles and trade-offs. It is Phase 4 of the [plan](../../plan.md) and the door to tissues.

## The end of the "well-stirred glass"

In docs 01–03 the medium was a perfectly mixed tank: all the resource was everywhere at once. In reality, nutrient **diffuses** from where it is concentrated, and waste accumulates around whoever produces it. The consequences are profound:

- A cell in the middle of an abundant resource eats more than one at the edge.
- A cell's waste **poisons its neighbors**, not everyone equally.
- The **shape of space** appears: edges, gradients, refuges. Competition is no longer only about speed; it also becomes about **position**.

![Space, diffusion and cell profiles on the grid](../images/M04-space-diffusion.png)

## Diffusion: the heat equation

Resource and waste propagate by **diffusion**, governed by the heat (Fick) equation:

$$\frac{\partial C}{\partial t} = D_C\,\nabla^2 C$$

- $C$: concentration of the chemical (resource or waste) at each point in space.
- $D_C$: diffusion coefficient (how fast it spreads).
- $\nabla^2 C$: "how much each point deviates from the average of its neighbors" — if a point is more loaded than its surroundings, it loses; if less, it gains. Diffusion **flattens gradients**.

On a discrete 2D grid (each cell occupies grid cells), this is implemented as a weighted average of the neighboring cells at each step. It is the same equation that describes how coffee cools down: what changes is the scale and the fact that resource is **consumed** by the cells and waste is **produced** by them.

### Biology-space coupling

Each cell, at each step:

1. **Consumes** local resource (Monod, doc 01) → its cell's concentration drops.
2. **Produces** local waste → its cell's concentration rises.
3. **Diffuses** the medium: resource and waste are redistributed between neighboring cells.
4. **Grows/dies/divides** according to its local state (inherited from docs 01–03).

The result is a **reaction-diffusion** system: reaction (the cell's equations) + diffusion (space). It is the standard framework of morphogenesis and spatial ecology.

## Specialization: types as parameter profiles

The plan's key decision (D5 of the journal): **there is no different code per cell type**. A cell type is a **parameter profile** — a way of restricting the space of $\theta$:

| Type | Simulated profile | trade-off |
|---|---|---|
| **Generic** (balance) | Doc 01 default values | No advantage nor cost: middle of the road |
| **"Muscle"** | High energy demand, high waste tolerance (lactate) | Consumes a lot, but tolerates its own waste |
| **"Neuron"** | High investment in signaling, zero division | Does not reproduce: invests in "thinking" |
| **"Epithelial"** | Fast division, high resource dependence | Multiplices quickly but is fragile |

![Four cell types as distinct morphologies: generic, muscle, neuron and epithelial](../images/M04-cell-types.png)

Implementation: each type is a **restriction on the mutation space**. A "muscle" cell cannot mutate toward a "neuronal" profile without paying a viability cost (its $\theta$ stays bounded to the profile's region). That way differentiation **emerges** from the parameter dynamics, not from an `if type == ...` scattered through the engine.

Why this is powerful: one single engine simulates entire tissues, and "typing" a cell = restricting its parameter space. Specialization stops being code and becomes **data** (just another profile).

## Cellular Potts: the way to realistic tissues

If you want real tissue physics (cells that deform, adhere, rearrange), the recommended framework is the **Cellular Potts Model** (CPM), via [CompuCell3D](https://compucell3d.org/):

- Each cell occupies a set of grid cells and "belongs" to a type.
- The dynamics minimize an **energy function** (adhesions, membrane tensions, volume) with a Monte Carlo algorithm (cells flipping with probability according to the energy change).
- It is written in C++ but is **scripted in Python** — it fits decision D4 of the project.

Glazier & Graner (1993) founded the model; CompuCell3D includes tutorials (one is literally "cell that eats and divides"). **Do not start here**: CPM is powerful but hard to debug; first the own grid with simple diffusion (above) is consolidated, and CPM is evaluated if tissue realism is needed (decision D6 of the journal).

## For the simulation

1. **Space**: a 2D grid (e.g. $100\times100$ cells) with concentration maps for resource and waste; each cell occupies one cell and consumes/produces in it.
2. **Diffusion**: at each step, replace each cell's concentration with a weighted mixture of itself and its neighbors (weight = diffusion coefficient $D_C$).
3. **Cell profiles**: a table of parameter profiles (generic/muscle/neuronal/epithelial) that **restrict** each type's mutation ranges.
4. **Phase deliverable**: lineages that compete/colonize the terrain, with optional differentiation (a generic cell that "specializes" by switching profiles at the cost of division speed).
5. **Final criterion of the plan**: specialized cell types with visibly distinct and stable behaviors.

## Sources

- [Diffusion equation](https://en.wikipedia.org/wiki/Diffusion_equation) — the heat equation and its application to concentration.
- [Cellular Potts model](https://en.wikipedia.org/wiki/Cellular_Potts_model) and Glazier & Graner, *Phys. Rev. E* 47, 2128 (1993).
- [CompuCell3D](https://compucell3d.org/) — open-source CPM framework, scriptable in Python.
- [Cellular differentiation](https://en.wikipedia.org/wiki/Cellular_differentiation) and OpenStax *Anatomy and Physiology 2e* (histology/cell types).
- [02-population-and-environment.md](02-population-and-environment.md) and [03-reproduction-and-mutation.md](03-reproduction-and-mutation.md) (what this phase is built on).