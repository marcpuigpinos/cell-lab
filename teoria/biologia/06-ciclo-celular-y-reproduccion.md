> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 06 — Ciclo celular y reproducción

La célula **no se limita a crecer y vivir**: vive un ciclo, copia su ADN y se parte en dos hijas. Este documento es la base directa de la mecánica de reproducción (Fase 2–3).

## El ciclo celular

```
        ┌───────────────────────────┐
        │      INTERFASE            │
        │  G1 (crece) → S (copia    │       M (mitosis +
        │  ADN) → G2 (prepara)      │──►    citocinesis)
        └──────▲────────────────────┘             │
               │            hijas entran en G1 ◄──┘
```

![El ciclo celular como anillo de fases: interfasa G1-S-G2 y fase M](../imagenes/06-ciclo-celular.png)

| Fase | Qué pasa | Análogo en el simulador |
|---|---|---|
| **G1** | La célula crece, fabrica proteínas, decide si dividirse | acumular biomasa/energía hasta umbral |
| **S** | Replicación del ADN (duplica la información) | copiar el vector de parámetros θ |
| **G2** | Comprobaciones y preparación | "checkpoint": ¿hay recurso/energía suficiente? |
| **M** | Mitosis: el ADN condensado se separa en dos | asignar θ a cada hija |
| **Citocinesis** | La membrana se estrangula: dos células hijas | partir la biomasa/energía entre las dos |

## Checkpoints: el "sí, puede dividirse"

La célula tiene puntos de control (p. ej. *checkpoint* G1/S y G2/M) que preguntan:

- ¿El ADN está íntegro? (si hay daño, se detiene la división para reparar)
- ¿Hay suficiente tamaño/recursos?
- ¿Las señales externas lo permiten? (crecimiento, contacto…)

Si falta algo → la célula **se detiene** (se queda quieta, o entra en quiescencia G0) o, si el daño es irreversible, muere programadamente (doc 07).

**Para el modelo:** la división debe ser **condicional**: solo si `energia > umbral` y (opcionalmente) hay biomasa suficiente. Esto genera de forma natural el "crecer → dividir → repartir" que da las dinámicas poblacionales.

## Tipos de división

| | Procariota (fisión binaria) | Eucariota (mitosis) |
|---|---|---|
| Complejidad | mínima: la célula se alarga y se parte en dos | huso, condensación, separación de cromosomas… |
| Duración | ~20–60 min | ~8–24 h |

Para la célula genérica usaremos la versión **abstracta**: "al superar el umbral, se divide en dos hijas que reparten el contenido". No simularemos huso ni cromosomas (no cambian el presupuesto vital).

## Reparto entre hijas

En biología real la citocinesis suele ser **simétrica** (dos células casi iguales) pero no exacta; el reparto de orgánulos es aproximadamente al azar (fenómeno de *estocasticidad*). Esto es valioso para el modelo: introduce **ruido** en la herencia además de la mutación puntual.

## ¿Inmortalidad?

Las células somáticas tienen un límite de divisiones (telómeros se acortan → *senescencia*, código de Hayflick ~50 divisiones). Las células germinales y cancerosas esquivan el límite. Para la célula genérica **no modelaremos senescencia** al principio; es candidata a parámetro futuro (edad máxima → límite de divisiones).

## Para la simulación

Reglas de reproducción de la célula genérica:

1. **Condición de división:** $E \ge E_{div}$ (y biomasa repartible).
2. **Acción:** crear 2 hijas; repartir biomasa y energía (simétrico + ruido opcional).
3. **Herencia:** cada hija copia θ de la madre con mutación (doc 08): $\theta_{hija} = \theta_{madre} + \varepsilon$.
4. **Cooldown:** no puede dividirse inmediatamente otra vez (opcional: tiempo mínimo entre divisiones).
5. **Fracaso opcional:** si el reparto deja a una hija por debajo del umbral mínimo → muere (mortalidad infantil emergente).

## Fuentes

- OpenStax *Biology 2e*, cap. "The Cell Cycle" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [El ciclo celular](https://es.khanacademy.org/science/biology/cell-division)
- Alberts et al., *Molecular Biology of the Cell* (6ª ed.), capítulo "The Cell Cycle" — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)