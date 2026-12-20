> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 02 — Población y entorno

Este documento escala el modelo de una célula (doc [01](01-modelo-EDO-una-celula.md)) a **N células compitiendo por un recurso compartido**, con residuo global. Es la Fase 2 del [plan](../../plan.md): el primer modelo que produce **fenómenos emergentes** (auge-caída, competencia) que no están escritos en ninguna ecuación individual.

## De una célula a una población

La célula genérica del doc 01 tiene estado $(E, S, W)$. En una población pasamos a dos niveles:

- **Individuo**: cada célula conserva su estado $(E_i, S, W)$ — herencia directa del doc 01 (esto es lo que hace del modelo un **agent-based model**: cada agente lleva su propia historia).
- **Entorno**: el recurso $S$ y el residuo $W$ son ahora **globals** (compartidos), porque en un medio bien mezclado todas las células "beben del mismo vaso".

Dos formas de escalar, según lo que queramos estudiar:

| Enfoque | Qué es | Cuándo usarlo |
|---|---|---|
| **Modelo de medias** | una sola EDO para la población $N$ completa | Entender la dinámica global sin coste de $N$ agentes |
| **Agent-based (ABM)** | $N$ células Individuo + medio global | Competencia heterogénea, efectos espaciales, herencia |

El plan empieza por el modelo de medias (más fácil de validar analíticamente) y migra a ABM cuando hace falta heterogeneidad.

## El crecimiento logístico

Sin restricciones, la población crecería exponencialmente (como $E$ en el doc 01). Pero el medio tiene una **capacidad de carga** $K_{car}$: el número máximo de células que puede sostener. El término que frena el crecimiento es $(1 - N/K_{car})$:

$$\frac{dN}{dt} = \mu(S)\left(1 - \frac{N}{K_{car}}\right)N - \mu_{death}(W)\,N$$

- $\mu(S)$: la tasa de crecimiento específico de Monod (doc 01) — depende del recurso.
- $(1 - N/K_{car})$: freno por hacinamiento; cuando $N \to K_{car}$, el crecimiento → 0.
- $\mu_{death}(W)$: mortalidad dependiente del residuo (toxina del medio).

![Población y quimiosostat: reactor, recurso fresco y parábola logística](../imagenes/M02-quimiosostat.png)

### La parábola logística

El factor $(1 - N/K_{car})N$ es una parábola en $N$ con ceros en $N=0$ y $N=K_{car}$. Sus puntos de equilibrio revelan la estabilidad del sistema:

- $N = 0$: equilibrio **inestable** (una célula introducida crece).
- $N = K_{car}$: equilibrio **estable** (la población se estabiliza en la capacidad de carga).

Entender estos equilibrios antes de simular es la forma más barata de detectar errores (nivel 1 de validación del doc 00).

## El quimiosostat: recurso en flujo constante

Si dejáramos el recurso fijo, se agotaría y la población colapsaría. Un **quimiosostat** (chemostat) es un reactor donde el recurso entra fresco y la mezcla (con células y residuo) sale a la misma velocidad:

$$S' = D\,(S_{in} - S) - \frac{1}{Y_{E/S}}\,\mu(S)\,N$$

- $D$: **tasa de dilución** (qué rápido se renueva el medio).
- $S_{in}$: concentración de recurso **en la entrada** (nutriente fresco).
- El término $-\frac{1}{Y_{E/S}}\mu(S)N$: consumo por toda la población.

El término $D(S_{in} - S)$ es un **aporte/reposición**: tira de $S$ hacia $S_{in}$. Si $D$ es alta, el recurso nunca falta (medio rico); si $D$ es baja, el recurso escasea y la población se regula por hambre. $D$ es, por tanto, **la perilla con la que controlamos la riqueza del entorno** — la variable experimental clave de la Fase 2.

## Fenómenos emergentes esperados

Este es el objetivo de la fase: que aparezca comportamiento que no está en ninguna ecuación aislada.

1. **Auge-caída**: con recurso que se agota, la población primero crece (auge por recurso), luego consume y acumula residuo, y colapsa (caída por hambre/toxicidad). El ciclo se repite si el reactor repone recurso.
2. **Competencia**: si las células tienen distintos $\theta$ (distinta $\mu_{max}$ o $K_s$), con recurso escaso gana la más **eficiente** (bajo $K_s$); con recurso abundante, la más **rápida** (alta $\mu_{max}$). Es el trade-off evolutivo del que hablará el doc 03.
3. **Efecto fundador**: una población pequeña es vulnerable a la variación aleatoria (deriva); correr la misma simulación dos veces da resultados distintos → promediar sobre muchas corridas.

## Para la simulación

1. **Arquitectura**: clase `Celula` (estado $(E, S, W)$ + $\theta$, herencia del doc 01) + entorno con $S$, $W$ globales y tasa de dilución $D$.
2. **Dos implementaciones**: primero el modelo de medias (EDO de $N$) para validar contra la parábola logística y los equilibrios; después el ABM con $N$ agentes reales.
3. **Perilla experimental**: barrer $D$ (riqueza del medio) y observar el régimen:colapso, auge-caída o equilibrio en $K_{car}$.
4. **Criterio de avance 2→3** (plan): la población muestra dinámica estable o ciclos explicables con el modelo. Si los ciclos son inexplicables, hay un término que falta.

## Fuentes

- [Logistic function](https://en.wikipedia.org/wiki/Logistic_function) — capacidad de carga y forma sigmoidea.
- [Chemostat](https://en.wikipedia.org/wiki/Chemostat) — el reactor de recurso en flujo constante.
- [Agent-based model](https://en.wikipedia.org/wiki/Agent-based_model) — el paradigma de "$N$ agentes + medio".
- [01-modelo-EDO-una-celula.md](01-modelo-EDO-una-celula.md) (estado individual y cinética de Monod).