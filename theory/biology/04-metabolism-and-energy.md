> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 04 — Metabolism and energy

Metabolism is **everything** chemical the cell does to stay alive. It is the heart of the simulation: it is what turns "food" into "life" (and into garbage).

## Two faces

| | Definition | Example |
|---|---|---|
| **Anabolism** | Building complex molecules (costs ATP) | protein synthesis, growth |
| **Catabolism** | Breaking molecules down (releases ATP) | breaking down glucose |

The cell lives on the **balance between the two**: it eats (catabolism) to build and repair (anabolism).

## ATP: the energy currency

- A molecule with 3 phosphates; breaking the terminal bond (ATP → ADP + phosphate) releases ~30.6 kJ/mol available for use.
- It is not long-term storage (that is glycogen/lipids), it is **immediately spendable**: every reaction that "costs" is paid with ATP.
- A human cell consumes and regenerates approximately **its own weight in ATP per day** → constant recycling is vital.

Consequence for the model: energy is a **continuous budget** with intake (nutrient absorption) and spending (maintenance + construction + active transport).

## The glucose pathway (simplified scheme)

![The glucose pathway: glycolysis → pyruvate → Krebs → electron transport chain (~30–32 ATP); without O₂ it ferments to lactate; waste CO₂ + H₂O](../images/04-glucose-pathway.png)

Essential points for the simulation:

1. **Yield**: from 1 glucose you get ~30–32 ATP with oxygen (aerobic) or only 2 without oxygen (fermentation). *We will always assume aerobic (we simplify it).*
2. **Waste**: oxidizing glucose produces CO₂ and water; CO₂ is the natural candidate for the simulator's "waste". (Fermentation would produce lactate, another kind of waste; we keep that for future specialized cells.)
3. **Oxygen** is a co-star of the balance; for the generic cell we will fold it into the "resource" or ignore it.

## The global equation (the one worth memorizing)

$$\underbrace{C_6H_{12}O_6}_{\text{glucose}} + 6\,O_2 \;\longrightarrow\; 6\,CO_2 + 6\,H_2O + \text{energy (ATP + heat)}$$

It is literally "eat and expel waste": concentrated matter enters (glucose + O₂), dispersed low-energy matter leaves (CO₂ + H₂O) + useful energy. **The disorder generated (entropy) is the waste.**

## Maintenance vs. growth

Not all produced energy goes to growth:

- **Basal maintenance**: repairing proteins, membrane pumps, keeping the cytoskeleton. It is a continuous cost proportional to the existing biomass. If it is not covered → the cell "stays alive" but does not grow; if it is exhausted → death.
- **Growth**: the surplus is converted into new biomass (more organelles, more membrane).
- **Reserve**: in real conditions there is storage (glycogen, lipids); for the generic cell a small energy cushion will suffice.

This split (intake − maintenance − growth + reserve) is exactly the mathematical skeleton of Phase 1.

![Energy budget of the cell: intake, spending and the fate of the surplus](../images/04-energy-budget.png)

## Efficiency: an important number

The conversion of glucose's chemical energy into ATP has an efficiency of ~30–35% (≈30–32 ATP × 30.5 kJ/mol, versus the ~2,870 kJ/mol released when 6 CO₂ + 6 H₂O form from glucose): the rest is lost as **heat**. For the model: not all absorbed nutrient becomes biomass; there is a **yield** $Y < 1$ and a discarded fraction (heat + CO₂).

## For the simulation

1. **Intake**: absorbed nutrient (doc 03) × yield $Y_{biomass/nutrient}$.
2. **Fixed cost**: maintenance proportional to biomass: $m \cdot B$.
3. **Variable cost**: building biomass and dividing costs additional energy.
4. **Waste**: CO₂ production proportional to the metabolized nutrient, with constant $Y_{CO2/nutrient}$.
5. **Clear states**: "hungry" (intake < maintenance) → E decreases; "satisfied" → growth; "saturated" → reserve full, growth is slowed.

These five rules are the minimal model of Phase 1.

## Sources

- OpenStax *Biology 2e*, chs. "Cellular Respiration" and "Photosynthesis" (to understand the full cycle) — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Cellular respiration](https://es.khanacademy.org/science/biology/cellular-respiration)
- Alberts et al., ch. 14 "Energy Transduction: Mitochondria and Chloroplasts" and the energy-metabolism chapters (6th ed.) — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)