> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 07 — Homeostasis and cell death

A cell is not a passive sack: it **actively regulates its internal state** and has self-destruction programs when the damage is irreversible. This is the logic of the simulator's two survival "switches".

## Homeostasis: keeping the balance

The cell keeps stable:

- **Internal pH** (slightly alkaline, ~7.2–7.4)
- **Ionic concentration** (little Na⁺ inside, lots of K⁺; sodium-potassium pump, doc 03)
- **Membrane potential** (~−70 mV)
- **Temperature and osmolarity** (water in/out by osmosis)

All of this **costs ATP** (active transport). If metabolism fails, the gradients collapse → death.

Typical mechanisms:

- **Negative feedback**: if X rises, its own production is slowed (e.g. excess glucose → storage).
- **Stress responses**: scarce oxygen → switch to anaerobic metabolism; DNA damage → stop the cycle (doc 06) and repair.

**For the model:** homeostasis translates into **thresholds and feedback**: if energy falls, the cell prioritizes maintenance over growth; if waste rises, metabolism is slowed or death is triggered.

## Two ways to die

| | Apoptosis (programmed death) | Necrosis (traumatic death) |
|---|---|---|
| Cause | activated genetic program (irreparable damage, aging, signals) | acute physical/chemical damage (extreme lack of nutrients/oxygen, toxin) |
| Process | the cell "orderly dismantles": it fragments and its remains are recycled by neighbors | the cell **bursts**: contents to the outside |
| Consequence for the environment | clean: lysosomes/neighbors recycle | **dirty**: the content becomes toxic waste for neighboring cells |
| Analog in the simulator | `death()` with biomass recycling into the medium | `necrosis()` that releases extra waste into the medium |

This nuance matters for the project: death is not just "disappearing", it is **returning matter to the system**, cleanly (apoptosis) or dirtily (necrosis). Necrosis creates negative feedback on the population itself (more death → more waste → more death): the basis of the collapse cycles of Phase 2.

![Homeostasis and the two death switches: apoptosis (clean) and necrosis (dirty)](../images/07-homeostasis-death.png)

## Waste: the role of lysosomes

- **Autophagy**: the cell partially eats itself to recycle in famine (a real short-term survival mechanism: it consumes its own biomass to generate ATP).
- **Lysosomes**: digest waste and old organelles. If a waste cannot be digested or accumulates, it is toxic.

**For the model:** autophagy is a very interesting optional rule: "if energy < hunger threshold but biomass > 0, consume biomass to gain energy". It lets a cell survive short periods of scarcity.

## Aging (optional, for the future)

Telomere shortening → senescence → limit of ~50 divisions (doc 06). For the generic cell we leave it out; candidate for a parameter in advanced phases.

## For the simulation

1. **Death thresholds:**
   - Energy < $E_{min}$ sustained → necrosis (or apoptosis if there is biomass to recycle).
   - Medium waste > $W_{toxic}$ → stress → higher mortality.
2. **Spending priority:** maintenance > growth (the cell "fills its belly" before "creating").
3. **Recycling at death:** the biomass of the dead cell returns to the medium (apoptosis) or becomes waste (necrosis).
4. **Optional metabolic stress:** high waste concentration reduces metabolic efficiency (it does not kill directly, it slows down).

## Sources

- OpenStax *Biology 2e*, ch. "Apoptosis" (within "Cell Communication and the Cell Cycle") — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Cell death](https://es.khanacademy.org/science/biology/cell-division)
- Alberts et al., *Molecular Biology of the Cell* (6th ed.), chapters "The Cell Cycle" and "Programmed Cell Death" — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)