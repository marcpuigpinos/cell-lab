> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Theory — From the living cell to the mathematical model

Theoretical documentation of the project, organized in two blocks. This folder is the English mirror of [teoria/](../teoria/) (which stays in Spanish); both trees document the same content.

| Block | Folder | Content |
|---|---|---|
| **Biology** | [biology/](biology/) | What a generic cell is and does. Only the point equation that is needed; the full equations go in the other block. |
| **Modeling** | [modeling/](modeling/) | How to translate that biology into equations and simulation. |

The figures illustrating the documents live in [images/](images/): 16 diagrams generated with [scripts/generate_diagrams.py](../scripts/generate_diagrams.py) (formerly `generar_diagramas.py`) using `--lang en`, plus 6 AI-generated biological illustrations (image model `qwen-image-2.1-turbo`, hand-reviewed). All are deliberately versioned, not artifacts.

## Reading order (biology block)

Read in order; each document assumes the previous one.

1. [01 — What is a cell](biology/01-what-is-a-cell.md) — cell theory, scales, types
2. [02 — Organelles and structure](biology/02-organelles-and-structure.md) — the "parts" and their functions
3. [03 — Membrane and transport](biology/03-membrane-and-transport.md) — how food comes in and waste goes out
4. [04 — Metabolism and energy](biology/04-metabolism-and-energy.md) — ATP, the "energy currency"
5. [05 — DNA, genes and proteins](biology/05-dna-genes-and-proteins.md) — hereditary information
6. [06 — Cell cycle and reproduction](biology/06-cell-cycle-and-reproduction.md) — how a cell divides
7. [07 — Homeostasis and cell death](biology/07-homeostasis-and-cell-death.md) — regulation, apoptosis, necrosis
8. [08 — Mutation and variation](biology/08-mutation-and-variation.md) — copying errors and evolution
9. [09 — The generic cell](biology/09-generic-cell.md) — **synthesis**: full specification of the cell we are going to simulate

Then, in the [modeling](modeling/) block — one document per phase of the plan:

- [00 — Introduction to modeling](modeling/00-introduction-to-modeling.md) — how biology becomes equations
- [01 — The ODE model of a cell](modeling/01-ode-model-of-a-cell.md) — Phase 1: the ODE system of one cell
- [02 — Population and environment](modeling/02-population-and-environment.md) — Phase 2: competition for resource, chemostat
- [03 — Reproduction and mutation](modeling/03-reproduction-and-mutation.md) — Phase 3: division with inheritance and Gaussian mutation
- [04 — Space, tissues and specialization](modeling/04-space-tissues-specialization.md) — Phase 4: diffusion, grid and parameter profiles

## Convention

- Each document ends with a **"For the simulation"** section that connects the theory with what will have to be implemented (bridge to `modeling/` and [plan.md](../plan.md)).
- Sources are cited at the end of each document.