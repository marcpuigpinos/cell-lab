> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 02 — Orgánulos y estructura

La célula genérica es como una **fábrica autopropulsada**. Cada orgánulo es una "estación de trabajo"; entender la fábrica nos da el mapa de lo que hay que simular. No necesitamos simular todos los orgánulos: bastan los que afectan a la vida (energía, materiales, reproducción).

## Piezas grandes (visibles al microscopio óptico)

| Orgánulo | Función real | Relevancia para la simulación |
|---|---|---|
| **Membrana plasmática** | Frontera selectiva; controla entradas/salidas | Alta: define el flujo de materia/energía (doc 03) |
| **Núcleo** | Alberga el ADN; manda sobre la actividad celular | Media: codifica los "parámetros" de la célula (doc 05) |
| **Mitocondrias** | Respiración celular: convierten nutrientes en ATP | Alta: motor energético (doc 04) |
| **Ribosomas** | Fabrican proteínas a partir de instrucciones del ARN | Baja (simplificar): los tratamos como "coste de producción" |
| **Retículo endoplasmático (RE)** | Sintetiza y transporta proteínas/lípidos | Baja |
| **Aparato de Golgi** | Embala y envía proteínas | Baja |
| **Lisosomas** | Digestión y reciclaje de desechos | Media: gestionan los residuos (doc 07) |
| **Citosqueleto** | Estructura y transporte interno | Muy baja |
| **Centrosomas** | Organizan el huso durante la división | Media (solo en doc 06) |

![La célula animal y sus orgánulos: membrana plasmática, citoplasma, núcleo, mitocondria, ribosomas, retículo endoplasmático, aparato de Golgi, lisosomas y citosqueleto](../imagenes/02-organulos-celula.png)

## Compartmentación: por qué importa

Las células eucariotas dividen el trabajo en "habitaciones" separadas por membranas. Esto les permite:

- Concentrar reactivos donde hace falta (reacciones más eficientes).
- Aislar procesos peligrosos (digestión lisosomal, ADN en el núcleo).
- Regular cada proceso por separado (homeostasis interna).

Para el modelo, la compartmentación sugiere que el estado interno de la célula es un **vector de variables** (energía, biomasa, reservas, residuos), no un único número.

## El citoplasma

Gel acuoso donde flotan los orgánulos. Contiene:

- **Citosol**: agua (~70–80%), sales, moléculas orgánicas.
- **Suspensión de orgánulos** y citosqueleto.

En la simulación el citoplasma es el "inventario" de la célula: lo que tiene dentro en cada instante.

## Adhesión celular (concepto clave para fases futuras)

Las células no flotan aisladas: se **adheren** entre sí y a la matriz exterior, y se comunican por señales químicas. En Fase 4 (tejidos) esto se modelará como interacción entre agentes vecinos (adhesión, difusión local).

## Para la simulación

De la "fábrica" nos quedamos con 4 subsistemas esenciales:

1. **Frontera** (membrana) → entrada de nutriente, salida de residuo.
2. **Motor** (mitocondrias) → Conversión nutriente → energía.
3. **Inventario** (biomasa) → acumula materia para crecer y dividir.
4. **Central de mando** (núcleo + ribosomas) → parámetros heredables y su mutación.

![La célula como fábrica: los 4 subsistemas esenciales que modelamos](../imagenes/02-subsistemas-fabrica.png)

Lo demás (Golgi, RE, citosqueleto…) lo ignoramos en la célula genérica: son detalles que no cambian el presupuesto vital.

## Fuentes

- OpenStax *Biology 2e*, cap. "Eukaryotic Cells" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Orgánulos celulares](https://es.khanacademy.org/science/biology/structure-of-a-cell/eukaryotic-cell-organelles)
- Alberts et al., cap. 4 "The Physical Basis of the Cell" — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)