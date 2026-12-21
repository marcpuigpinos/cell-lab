> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 01 — What is a cell

## Cell theory

Three fundamental principles (following Schleiden, Schwann and Virchow, 19th century):

1. **All living organisms are made of cells.**
2. **The cell is the basic unit of life**: it is the smallest entity that performs all vital functions (feeding, energizing, responding, reproducing).
3. **Every cell comes from a preexisting cell** (by division; never spontaneous generation).

Direct consequence for the project: our simulated cell must perform the functions of point 2, and to be "born" it must be produced by another cell (division). No organism appears out of nowhere.

## Scales

| Entity | Typical size | Reference |
|---|---|---|
| Small molecule (glucose) | ~1 nm | |
| Virus | 20–300 nm | |
| Typical bacterium | 1–5 µm | |
| **Generic animal cell** | 10–30 µm | |
| Plant cell | 10–100 µm | |
| Human oocyte | ~100 µm | almost visible to the naked eye |
| Neuron with axon | up to ~1 m long | extreme case of specialization |

In the simulation we will work in **relative units without absolute physical scales**: what matters are the relations (available vs. consumed energy), not micrometers.

## Prokaryotes vs. eukaryotes

| | Prokaryote (bacteria) | Eukaryote (animal / plant / fungus) |
|---|---|---|
| Nucleus | No; free DNA in the *nucleoid* | Yes; DNA enclosed in the nucleus |
| Membrane-bound organelles | No | Yes (mitochondria, reticulum, Golgi…) |
| Reproduction | simple binary fission | mitosis + cytokinesis |
| Complexity | lower | higher |

![Two kinds of cell: a prokaryotic bacterium and an eukaryotic animal cell](../images/01-prokaryote-vs-eukaryote.png)

**Theoretical decision T1:** we will model a **simplified generic eukaryotic cell**. We treat mitosis abstractly (doc 06); what matters to us is the *energy budget*, not the complete molecular mechanics.

## Levels of organization

We focus on the **cell** level (our unit of simulation). Phase 4 of the plan introduces tissues: groups of cells sharing a medium.

![Levels of biological organization: the cell is the simulation unit of the project](../images/01-organization-levels.png)

## What makes something "alive"?

The vital functions every cell performs and that our model must cover:

1. **Exchange with the environment**: taking in matter and energy, expelling waste (docs 03 and 04).
2. **Metabolism**: transforming nutrients into energy and biomass (doc 04).
3. **Store and use information**: DNA → proteins (doc 05).
4. **Keep the internal balance**: homeostasis (doc 07).
5. **Reproduce**: grow and divide (doc 06).
6. **Vary**: reproduction is not perfect → mutation (doc 08).

## For the simulation

- The cell is the **atomic unit** of the simulator: an agent with internal state and boundary.
- It must have: a permeable boundary, an energy budget, genetic material (encoded as parameters), the capacity to grow, divide and die.

## Sources

- Alberts et al., *Molecular Biology of the Cell*, ch. 1 — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)
- OpenStax *Biology 2e*, chs. "The Chemical Foundations of Life", "The Cell" and "Structure and Function of Plasma Membranes" — [openstax.org/details/books/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Structure of a cell](https://es.khanacademy.org/science/biology/structure-of-a-cell)