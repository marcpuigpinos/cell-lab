> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 03 — Membrane and transport

The plasma membrane is the cell's **intelligent boundary**: a lipid bilayer with embedded proteins that decides what enters and what leaves. It is the physical basis of "eating" and "polluting" the environment, the two things we are going to simulate.

## Structure

- **Lipid bilayer**: phospholipids with a hydrophobic tail (that runs away from water) and a hydrophilic head. The result is a film that only lets small, nonpolar molecules pass freely (O₂, CO₂).
- **Membrane proteins**: channels, pumps and receptors that move or detect specific molecules.
- **Fluid mosaic** (*mosaic fluid* model): the membrane is not rigid; lipids and proteins move laterally.

## Passive transport (along the gradient, costs no energy)

| Mechanism | What it does | Analogy |
|---|---|---|
| **Simple diffusion** | Small molecules pass directly through the bilayer (O₂ in, CO₂ out) | Opening the window when it is hot |
| **Facilitated diffusion** | Channels/proteins carry polar molecules (glucose, ions) | Door with a guard |
| **Osmosis** | Diffusion of water across the membrane, toward the more concentrated side | Leveling the two containers |

The key: passive transport moves **along the concentration gradient** and self-cancels when the gradient equalizes.

## Active transport (against the gradient, costs ATP)

- **Sodium-potassium pump**: the most famous; exports 3 Na⁺ and imports 2 K⁺ spending 1 ATP. It maintains the cell's potential.
- **Endocytosis**: the membrane folds and **engulfs** large particles → brings them in vesicles ("eating" matter works like this: phagocytosis/pinocytosis).
- **Exocytosis**: internal vesicles **fuse** with the membrane and **expel** their content (waste, neurotransmitters).

**Key fact for the project:** the cell "eats" by *endocytosis* (large particles, costs ATP) or by transporters (small molecules, passive or active depending on the case); it "defecates" small gases (CO₂, O₂) by **simple diffusion** (passive, costs no ATP) and large waste by *exocytosis* (costs ATP). Important nuance for the model: **uptake is costly** (transporters + gradients), but **CO₂ removal is free** (it leaves on its own along its gradient).

![The lipid bilayer and its transport mechanisms: simple diffusion, facilitated diffusion, osmosis, active transport, endocytosis and exocytosis](../images/03-membrane-and-transport.png)

## Membrane potential and signaling

The membrane maintains a charge difference (approx. −70 mV in neurons) and receptors that detect molecules from the environment (hormones, nutrients). This lets the cell **respond** to its medium: more nutrient → more uptake; toxin → close up.

In the simulation, "responding" translates into decision functions: `uptake_rate = f(external_concentration)`.

## The membrane as a survival barrier

If the cell loses integrity (rupture, excess osmotic pressure), the content spills out and it dies. Osmosis can even burst it in too-dilute media (hemolysis) or dehydrate it in too-concentrated media (crenation). For our generic cell a simple **integrity threshold** will suffice.

## For the simulation

From all this biology comes a **flow scheme through the boundary**:

![Flows through the cell boundary: nutrient enters, CO₂ and waste leave](../images/03-membrane-flows.png)

1. **Uptake rate** growing with the external concentration, with saturation (it cannot absorb infinitely fast) → precursor of Monod kinetics.
2. **Energy cost**: absorbing and expelling subtracts from energy.
3. **Waste** appearing as a byproduct, proportional to metabolism.
4. **Unidirectional, local** exchange: what one cell absorbs or expels affects the shared medium.

## Sources

- OpenStax *Biology 2e*, ch. "Membrane Transport" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Membrane transport and osmosis](https://es.khanacademy.org/science/biology/membrane-transport-and-physiology-of-transport)
- Alberts et al., ch. 11 — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)