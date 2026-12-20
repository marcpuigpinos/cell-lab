> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 08 — Mutación y variación

La reproducción perfecta daría clones estáticos. La **imperfección de la copia** es el motor de la evolución: sin mutación no hay adaptación, y sin variación no hay selección que observar. Este documento es la base conceptual de la Fase 3.

## Origen de las mutaciones

1. **Errores de replicación**: la ADN polimerasa (la enzima que copia el ADN) comete errores en ~1 de cada 10⁵ bases; con sus mecanismos de revisión (*proofreading*) y los sistemas de reparación celular, la tasa final baja a ~1 error por cada 10⁹–10¹⁰ bases en humanos. Las bacterias se replican cada ~20 min: aunque su tasa por base sea parecida, acumulan miles de copias al día y la variación se propaga muy rápido por la población.
2. **Daño ambiental**: radiación UV, rayos X, productos químicos (mutágenos) → roturas o cambios químicos en bases.
3. **Errores en la reparación**: intentos fallidos de arreglar el ADN pueden fijar el cambio.

Tipos de mutación a nivel de secuencia: sustitución (cambio de base), inserción/deleción (añadir/quitar), duplicaciones… Para nosotros el tipo da igual: **lo que importa es el efecto en el parámetro que codifica**.

## Mutación ≠ evolución

- **Mutación**: evento local, aleatorio, en una célula. Crea variación.
- **Evolución (por selección natural)**: proceso poblacional. La variación existente se filtra por el entorno: los parámetros que funcionan mejor se reproducen más → se vuelven frecuentes.

La mutación es **aleatoria con respecto a la necesidad**: la célula no muta "porque le falta recurso". La adaptación surge *después*, porque quien mutó hacia mejor rinde más. Esta es la propiedad emergente más importante del simulador: **debe mostrar adaptación sin haberla programado** (solo programamos azar + supervivencia diferencial).

## Tasa de mutación: el número clave

Es un **trade-off**:

- Tasa muy alta → demasiadas mutaciones dañinas ("carga mutacional"): la mayoría de las hijas son peores que la madre; la población puede colapsar.
- Tasa muy baja → apenas variación: la población no puede adaptarse a cambios de entorno; estancamiento.

Naturalmente existe una tasa óptima que depende del entorno (en entornos cambiantes conviene más variación). En humanos la tasa por división es del orden de 10⁻⁸–10⁻⁹ por base; en virus ARN, hasta 10⁻⁴. **Nosotros elegiremos $p_m$ como parámetro libre** y estudiaremos su efecto (eso es el experimento de Fase 3).

![Mutación como perturbación gaussiana de los parámetros y el trade-off de la tasa p_m](../imagenes/08-mutacion-gaussiana.png)

## Deriva genética

En poblaciones pequeñas, la frecuencia de una mutación cambia también por **azar** (deriva), no solo por selección. Efecto práctico: correr la simulación con la misma $p_m$ dos veces da resultados distintos → **hay que promediar sobre muchas corridas** (concepto clave para validar los experimentos de Fase 3).

## Mutación vs. reproducción sexual

Las células eucariotas sexuales recombinan el ADN de dos progenitores (más variación aún). La bacteria se divide asexualmente (clones + mutación). Para la célula genérica usaremos **reproducción asexual + mutación**: es el modelo mínimo y el que se simula en la mayoría de trabajos de evolución artificial. La reproducción sexual queda como extensión futura.

## Para la simulación

1. **Mecánica:** en cada división, para cada parámetro $\theta_i$ de la hija, con probabilidad $p_m$ se aplica una perturbación:
   $$\theta_i' = \theta_i + \varepsilon, \quad \varepsilon \sim \mathcal{N}(0, \sigma^2)$$
   (opcional: truncar θ' a rangos biológicamente plausibles, ej. eficiencia ∈ [0, 1]).
2. **Parámetros mutables candidatos:** $\mu_{max}$ (tasa máx. de crecimiento), $K_s$ (afinidad por el recurso), $Y$ (rendimiento), $E_{div}$ (umbral de división), tolerancia a residuos $W_{toxic}$.
3. **Fitness derivada:** ninguna variable "fitness" explícita; la supervivencia y reproducción resultantes de $\theta$ en el entorno son la medida de fitness.
4. **Protocolo experimental:** barrer $p_m \in \{0^+, 10^{-4}, 10^{-2}, 10^{-1}\}$ y medir población viva media, adaptabilidad (mejora de rendimiento tras cambio de entorno) y varianza entre corridas.

## Fuentes

- OpenStax *Biology 2e*, cap. "Mutations" y cap. "Descent with Modification" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Mutaciones](https://es.khanacademy.org/science/biology/heritability)
- Futuyma & Kirkpatrick, *Evolution* (cap. de mutación y población) — libro de texto estándar