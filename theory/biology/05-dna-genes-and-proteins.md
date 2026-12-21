> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 05 — DNA, genes and proteins

The cell is not only "chemistry": it is also **information**. DNA is the factory's blueprint; understanding why it is relevant gives us the mechanics of inheritance and mutation.

## The central dogma (simple version)

$$DNA \xrightarrow{\text{transcription}} RNA \xrightarrow{\text{translation}} Protein$$

- **DNA**: double helix with 4 bases (A, T, C, G). It stores the instructions.
- **Gene**: a fragment of DNA with the instruction to build a protein.
- **Protein**: a folded chain of amino acids; it does *all the practical work* (enzymes, structure, transport, signaling).
- The nucleus protects the original DNA; the copies (RNA) go out to work.

![The DNA double helix](../images/05-double-helix.png)

![The central dogma of molecular biology and its role in the model](../images/05-central-dogma-theta.png)

## Why it matters for the simulation

1. **Heredity**: cell division copies the DNA and distributes it → the daughters carry the mother's "instructions". In our model, the **cell's parameters are its genome**: they are inherited and mutate at division.
2. **Mutation**: copying DNA has errors (~1 per 10⁹ bases in humans after repairs). Errors in genes → defective proteins → altered traits that **can** be heritable.
3. **Variation → evolution**: if a mutation gives an advantage in the environment (e.g. metabolizing a scarce nutrient better), descendants keep it. This is Phase 3 in full.

**Theoretical simplification T2:** we will not simulate bases, genes or proteins. Each cell carries a **parameter vector** (metabolic efficiency, affinity for the resource, division threshold, waste tolerance…) that plays the role of the "genotype". Mutations perturb that vector (Phase 3).

## From phenotype to environment

Membrane proteins (transporters, receptors, doc 03) are the phenotype: what the cell *can do* depends on its DNA. In real biology the environment exerts **selection**: it is not that the cell "wants" to adapt; it is that the well-adapted ones survive and reproduce more.

This is crucial: **selection is a population effect, not an individual intention**. Our simulator must let adaptation arise without programming it (doc 08 and Phase 3).

## Gene expression: the cell "reads" according to context

The same cell can behave differently depending on what it expresses. In the generic cell we do not model this, but it is the conceptual door to **specialization** (Phase 4): a "muscle" cell and a "neuron" have the same DNA; they differ in which genes they express. In our model, specialization = a **different profile of expressed parameters**.

## For the simulation

- Each cell's "DNA" = vector $\theta = (\theta_1, \dots, \theta_n)$ of heritable parameters.
- Division (doc 06) copies $\theta$ to the daughter with possible mutation (doc 08): $\theta' = \theta + \varepsilon$.
- Environment-dependent variables (uptake rate, division threshold) are **derived** from $\theta$ + state, not stored duplicated.
- The differential survival/reproduction of different $\theta$ = the only "intelligence" of the system.

## Sources

- OpenStax *Biology 2e*, chs. "Molecular Basis of Heredity" and "Gene Expression" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [DNA and RNA](https://es.khanacademy.org/science/biology/dna-the-molecular-basis-of-heredity)
- Alberts et al., chs. 5–6 — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)