> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 05 — ADN, genes y proteínas

La célula no solo es "química": también es **información**. El ADN es el plano de la fábrica; entender por qué es relevante nos da la mecánica de herencia y mutación.

## El dogma central (versión simple)

$$ADN \xrightarrow{\text{transcripción}} ARN \xrightarrow{\text{traducción}} Proteína$$

- **ADN**: doble hélice con 4 bases (A, T, C, G). Almacena las instrucciones.
- **Gen**: fragmento de ADN con la instrucción de fabricar una proteína.
- **Proteína**: cadena de aminoácidos plegada; hace *todo el trabajo práctico* (enzimas, estructura, transporte, señalización).
- El núcleo protege el ADN original; las copias (ARN) salen a trabajar.

![La doble hélice del ADN](../imagenes/05-doble-helice.png)

![El dogma central de la biología molecular y su papel en el modelo](../imagenes/05-dogma-central-theta.png)

## Por qué importa para la simulación

1. **Herencia**: la división celular copia el ADN y lo reparte → las hijas llevan las "instrucciones" de la madre. En nuestro modelo, los **parámetros de la célula son su genoma**: se heredan y mutan en la división.
2. **Mutación**: copiar el ADN tiene errores (~1 por cada 10⁹ bases en humanos tras las reparaciones). Errores en genes → proteínas defectuosas → caracteres alterados que **pueden** ser heredables.
3. **Variación → evolución**: si una mutación da ventaja en el entorno (p. ej. metabolizar mejor un nutriente escaso), los descendientes la conservan. Esto es la Fase 3 completa.

**Simplificación teórica T2:** no simularemos bases, genes ni proteínas. Cada célula lleva un **vector de parámetros** (eficiencia metabólica, afinidad por el recurso, umbral de división, tolerancia a residuos…) que juega el papel del "genotipo". Las mutaciones perturban ese vector (Fase 3).

## Del fenotipo al entorno

Las proteínas de membrana (transportadores, receptores, doc 03) son el fenotipo: lo que la célula *puede hacer* depende de su ADN. En biología real el entorno ejerce **selección**: no es que la célula "quiera" adaptarse; es que las bien adaptadas sobreviven y reproducen más.

Esto es crucial: **la selección es un efecto de población, no una intención individual**. Nuestro simulador debe permitir que surja adaptación sin programarla (doc 08 y Fase 3).

## Expresión génica: la célula "lee" según el contexto

La misma célula puede comportarse distinto según lo que expresa. En la célula genérica esto no lo modelamos, pero es la puerta conceptual hacia la **especialización** (Fase 4): una célula "muscular" y una "neurona" tienen el mismo ADN; difieren en qué genes expresan. En nuestro modelo, la especialización = **perfil distinto de parámetros expresados**.

## Para la simulación

- El "ADN" de cada célula = vector $\theta = (\theta_1, \dots, \theta_n)$ de parámetros heredables.
- La división (doc 06) copia $\theta$ a la hija con posible mutación (doc 08): $\theta' = \theta + \varepsilon$.
- Las variables dependientes del entorno (tasa de absorción, umbral de división) se **derivan** de $\theta$ + estado, no se almacenan duplicadas.
- La supervivencia/reproducción diferencial de $\theta$ distintos = la única "inteligencia" del sistema.

## Fuentes

- OpenStax *Biology 2e*, caps. "Molecular Basis of Heredity" y "Gene Expression" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [ADN y ARN](https://es.khanacademy.org/science/biology/dna-the-molecular-basis-of-heredity)
- Alberts et al., caps. 5–6 — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)