> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 02 — Organelles and structure

The generic cell is like a **self-powered factory**. Each organelle is a "workstation"; understanding the factory gives us the map of what has to be simulated. We do not need to simulate every organelle: the ones that affect life are enough (energy, materials, reproduction).

## Big parts (visible under the light microscope)

| Organelle | Real function | Relevance for the simulation |
|---|---|---|
| **Plasma membrane** | Selective boundary; controls inputs/outputs | High: it defines the matter/energy flow (doc 03) |
| **Nucleus** | Houses the DNA; directs cell activity | Medium: it encodes the cell's "parameters" (doc 05) |
| **Mitochondria** | Cellular respiration: turn nutrients into ATP | High: the energy engine (doc 04) |
| **Ribosomes** | Build proteins from RNA instructions | Low (simplify): we treat them as "production cost" |
| **Endoplasmic reticulum (ER)** | Synthesizes and transports proteins/lipids | Low |
| **Golgi apparatus** | Packages and ships proteins | Low |
| **Lysosomes** | Digestion and recycling of waste | Medium: they manage waste (doc 07) |
| **Cytoskeleton** | Structure and internal transport | Very low |
| **Centrosomes** | Organize the spindle during division | Medium (only in doc 06) |

![The animal cell and its organelles: plasma membrane, cytoplasm, nucleus, mitochondrion, ribosomes, endoplasmic reticulum, Golgi apparatus, lysosomes and cytoskeleton](../images/02-cell-organelles.png)

## Compartmentalization: why it matters

Eukaryotic cells divide labor into "rooms" separated by membranes. This lets them:

- Concentrate reactants where needed (more efficient reactions).
- Isolate dangerous processes (lysosomal digestion, DNA in the nucleus).
- Regulate each process separately (internal homeostasis).

For the model, compartmentalization suggests that the cell's internal state is a **vector of variables** (energy, biomass, reserves, waste), not a single number.

## The cytoplasm

Aqueous gel where the organelles float. It contains:

- **Cytosol**: water (~70–80%), salts, organic molecules.
- **Suspension of organelles** and cytoskeleton.

In the simulation, the cytoplasm is the cell's "inventory": what it has inside at each instant.

## Cell adhesion (key concept for future phases)

Cells do not float in isolation: they **adhere** to each other and to the outer matrix, and communicate through chemical signals. In Phase 4 (tissues) this will be modeled as interaction between neighboring agents (adhesion, local diffusion).

## For the simulation

From the "factory" we keep 4 essential subsystems:

1. **Boundary** (membrane) → nutrient intake, waste output.
2. **Engine** (mitochondria) → nutrient → energy conversion.
3. **Inventory** (biomass) → accumulates material to grow and divide.
4. **Control center** (nucleus + ribosomes) → heritable parameters and their mutation.

![The cell as a factory: the 4 essential subsystems we model](../images/02-factory-subsystems.png)

The rest (Golgi, ER, cytoskeleton…) we ignore in the generic cell: they are details that do not change the vital budget.

## Sources

- OpenStax *Biology 2e*, ch. "Eukaryotic Cells" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Cell organelles](https://es.khanacademy.org/science/biology/structure-of-a-cell/eukaryotic-cell-organelles)
- Alberts et al., ch. 4 "The Physical Basis of the Cell" — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)