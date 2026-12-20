> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 03 — Reproducción y mutación

Este documento añade a la célula del doc 01 la capacidad de **dividirse de verdad** y a la población del doc 02 la capacidad de **heredar con mutación**. Es la Fase 3 del [plan](../../plan.md): aquí el modelo empieza a **evolucionar**, porque las hijas no son clones exactos de la madre.

## División binaria real

En el doc 01 la división era un evento puntual (se repartía la energía y se reiniciaba el estado). Ahora la división es un **proceso con herencia**:

1. Cuando $E > E_{div}$, la célula se divide en dos hijas.
2. Cada hija recibe **aproximadamente la mitad** del estado ($E$, y el acceso al medio).
3. Cada hija **hereda los parámetros** $(\theta_i)$ de la madre — su "genotipo" (decisión T2 del doc [09](../biologia/09-celula-generic.md): $\theta$ juega el papel del genoma, sin bases ni proteínas simuladas).

La herencia es lo que convierte la simulación en un sistema evolutivo: las características que ayudan a sobrevivir se transmiten.

![División con mutación gaussiana y derivado genético de un parámetro](../imagenes/M03-mutacion-lineaje.png)

## Mutación estocástica

La copia de los parámetros **no es perfecta**. Con probabilidad $p_m$ por división y por parámetro, la hija recibe una perturbación:

$$\theta_i' = \theta_i + \varepsilon, \qquad \varepsilon \sim \mathcal{N}(0, \sigma^2)$$

- $\varepsilon$: ruido gaussiano de desviación típica $\sigma$ (el "tamaño del paso" mutacional).
- $p_m$: qué **frecuencia** mutan las divisiones (en biología real ~$10^{-8}$–$10^{-9}$ por base; nosotros lo tomamos como parámetro libre y estudiamos su efecto).
- La perturbación puede ser dañina, neutra o beneficiosa según el entorno — exactamente como en la realidad (doc [08](../biologia/08-mutacion-y-variacion.md)).

Este es el mismo mecanismo que usa la **evolución artificial**: variar ligeramente a los "descendientes" y dejar que la selección natural del entorno haga el resto.

### Parámetros mutables candidatos

No todos los parámetros mutan, o no con la misma facilidad. Los candidatos naturales son los que afectan a la **bondad biológica** (fitness):

| Parámetro | Qué controla | trade-off |
|---|---|---|
| $\mu_{max}$ | Velocidad máxima de crecimiento | Rápido come mucho; con escasez, pierde |
| $K_s$ | Afinidad por el recurso | Bajo $K_s$ = eficiente con poco; alto = voraz |
| $E_{div}$ | Umbral para dividirse | Dividirse pronto arriesga; tarde, pierde oportunidades |
| $W_{toxic}$ | Tolerancia al residuo | Alta tolerancia = más resistencia, más coste |

**No hay una variable "fitness" explícita**: la bondad de $\theta$ la decide el entorno (¿cuántas hijas sobrevives y te divides?). Eso evita sesgar el modelo y hace que la adaptación **erija**, no esté programada.

## El trade-off evolutivo

La mutación sola no evoluciona nada: hace falta **selección**. Y la selección depende del régimen de recurso (doc 02):

- **Recurso abundante** ($D$ alta, $S \gg K_s$): gana la célula **rápida** (alta $\mu_{max}$), porque puede explotar el banquete antes que las lentas.
- **Recurso escaso** ($D$ baja, $S$ cerca de 0): gana la célula **eficiente** (bajo $K_s$), porque extrae el último nutriente.

Como el entorno no es estático (auge-caída del doc 02), la "mejor" estrategia cambia con el tiempo. Un experimento típico de Fase 3 es cambiar $D$ a mitad de la simulación y medir si la población se **readapta**.

## Deriva genética y ruido

En poblaciones pequeñas, la frecuencia de una mutación también cambia por **azar** (deriva), no solo por selección. Consecuencias prácticas:

1. **Promediar sobre muchas corridas**: correr la misma simulación dos veces da resultados distintos; una sola curva no prueba nada.
2. **Cuidado con las conclusiones**: una adaptación puede ser deriva, no selección. El protocolo debe comparar contra poblaciones mutantes y no mutantes.

## Para la simulación

1. **Mecánica de división**: al superarse $E_{div}$, crear dos agentes hijas con $E/2$ y parámetros heredados; aplicar mutación con probabilidad $p_m$ por parámetro.
2. **Mutación**: para cada $\theta_i$ de cada hija, con probabilidad $p_m$, sumar $\varepsilon \sim \mathcal{N}(0, \sigma^2)$ (opcional: truncar a rangos biológicamente plausibles).
3. **Experimento sistemático** (entregable de la fase): barrer $p_m \in \{0^+, 10^{-4}, 10^{-2}, 10^{-1}\}$ y $\sigma$, medir población viva media y adaptabilidad (mejora tras cambio de entorno). Gráfico: tasa de mutación vs. éxito.
4. **Criterio de avance 3→4** (plan): la mutación produce adaptación medible (mejora de fitness en al menos un régimen de recurso).

## Fuentes

- [Mutation](https://en.wikipedia.org/wiki/Mutation) y [tasa de mutación](https://en.wikipedia.org/wiki/Mutation_rate).
- [Evolutionary algorithm](https://en.wikipedia.org/wiki/Evolutionary_algorithm) — la mecánica de mutación en silicio.
- [Fitness landscape](https://en.wikipedia.org/wiki/Fitness_landscape) — cómo pensar la adaptación.
- [08-mutacion-y-variacion.md](../biologia/08-mutacion-y-variacion.md) (biología de la mutación y deriva genética).
- NetLogo Models Library — modelos de evolución celular ya implementados para comparar: [ccl.northwestern.edu/netlogo](https://ccl.northwestern.edu/netlogo/models/).