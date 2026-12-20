> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Plan: Simulador de procesos celulares

Objetivo: construir un software que simule células vivas — alimentación, metabolismo, residuos, reproducción y mutación — empezando por una **célula genérica** (cuya única función es "vivir") y especializándola después para distintos tipos celulares (muscular, neuronal, etc.).

Abordaje: **de lo simple a lo complejo**, validando cada fase antes de añadir detalles (ver [Simulating is not always understanding, arXiv:2608.06998](https://arxiv.org/abs/2608.06998), que argumenta a favor de modelos mínimos con jerarquías explícitas de complejidad).

---

## Fase 0 — Fundamentos teóricos (biología de la célula genérica)

**Objetivo:** documentar la biología mínima necesaria como *especificación* del software, sin requerir conocimientos previos de biología.

### Qué estudiar
- **Estructura y función de la célula eucariota**: membrana, citoplasma, núcleo, mitocondrias, ribosomas, lisosomas.
- **Metabolismo**: glucólisis, respiración celular, ATP como "moneda energética".
- **Homeostasis**: cómo la célula regula su medio interno.
- **Ciclo celular y mitosis**: fases (G1, S, G2, M), replicación del ADN, división binaria.
- **Mutación y variación**: errores de replicación del ADN, mutación puntual, variación heredable.

### Lecturas
- **Alberts et al., _Molecular Biology of the Cell_** (6ª ed.: cap. 1 "Cells", cap. 2 "Chemical Components of Cells", cap. 11 transporte de membrana, caps. 5–6 ADN, cap. de ciclo celular). Es el libro de referencia; los dos primeros capítulos son accesibles sin formación biomédica. Disponible en NCBI Bookshelf: [https://www.ncbi.nlm.nih.gov/books/NBK21054/](https://www.ncbi.nlm.nih.gov/books/NBK21054/)
- **OpenStax Biology 2e** (libro de texto gratuito; también hay edición en español, *Biología 2e*): el bloque de la célula está en "The Cell" y el de transporte en "Structure and Function of Plasma Membranes". Enlazamos la portada del libro (los enlaces profundos por capítulo cambian con frecuencia): [https://openstax.org/details/books/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Unidad: Biología de la célula](https://es.khanacademy.org/science/biology/structure-of-a-cell) — buena para una primera pasada visual.
- Conceptos de referencia rápida (Wikipedia, con fuentes): [Célula](https://es.wikipedia.org/wiki/C%C3%A9lula), [Mitosis](https://es.wikipedia.org/wiki/Mitosis), [Metabolismo](https://es.wikipedia.org/wiki/Metabolismo), [ATP](https://es.wikipedia.org/wiki/Adenos%C3%ADn_trifosfato), [Mutación (biología)](https://es.wikipedia.org/wiki/Mutaci%C3%B3n).

### Entregable
Una **especificación funcional** (documento o tabla en este repo) con:

| Elemento | Descripción |
|---|---|
| Estado de la célula | energía (ATP), biomasa/masa, edad, genoma (parámetros), tipo |
| Entradas | nutriente del medio, espacio disponible |
| Salidas | residuos al medio, células hijas (división), células muertas |
| Transiciones | crecer, dividirse, diferenciarse, morir (apoptosis/necrosis) |
| Condiciones de muerte | energía < umbral, toxicidad del residuo > umbral |

---

## Fase 1 — Modelo matemático de UNA célula

**Objetivo:** simular en Python (numpy + matplotlib) el ciclo de vida energético de una única célula mediante EDOs.

### Modelo
Variables de estado: energía `E`, recurso disponible `S`, residuo `W`.

Notación de rendimientos (para no reutilizar símbolos): $Y_{E/S}$ = energía retenida por unidad de recurso consumido; $Y_{W/S}$ = residuo generado por unidad de recurso consumido. El consumo de recurso se acopla al consumo por la relación estequiométrica $1/Y_{E/S}$.

- **Cinética de Monod** — tasa específica de crecimiento dependiente del recurso (Monod, 1949, *Ann. Inst. Pasteur*; descripción en [Wikipedia: Monod equation](https://en.wikipedia.org/wiki/Monod_equation)):

  $$\mu(S) = \mu_{max}\,\frac{S}{K_s + S}$$

- **Balance energético:**

  $$\frac{dE}{dt} = \underbrace{Y_{E/S}\,\mu(S)\,E}_{\text{asimilación}} - \underbrace{m\,E}_{\text{mantenimiento}}$$

  con $m$ = gasto basal. (En Fase 1 no hay biomasa explícita, así que el mantenimiento se aproxima como $m\,E$; cuando exista $B$, lo correcto es $m\,B$ — ver [09-celula-generic.md](teoria/biologia/09-celula-generic.md).)

- **Consumo de recurso** (ecuación que cierra el sistema; sin ella el caso "recurso agotado" no es formulable):

  $$\frac{dS}{dt} = -\,\frac{1}{Y_{E/S}}\,\mu(S)\,E$$

- **Residuo proporcional al consumo:**

  $$\frac{dW}{dt} = \underbrace{\frac{Y_{W/S}}{Y_{E/S}}\,\mu(S)\,E}_{\text{producción}} - \underbrace{\delta\,W}_{\text{eliminación/dilución}}$$

  ($\delta$ = eliminación/dilución del residuo. Equivale a $-\,Y_{W/S}\,dS/dt - \delta W$, pero escrita en términos del flujo metabólico para que no dependa de la deriva de $S$.)

- **División:** si $E > E_{div}$, la célula se divide. En la Fase 1 se modela como **evento puntual** (la célula reparte su energía y reinicia su estado); la división real con hijas emergentes llega en Fases 2–3.
- **Muerte:** si $E < E_{min}$ o $W > W_{toxic}$ (umbral de toxicidad del residuo).

### Parámetros del modelo (plantilla exigida por teoria/modelizacion/00)

Rangos **adimensionales/relativos** (no hay unidades físicas absolutas, ver doc 01). `→` = pendiente de calibrar en la implementación.

| Parámetro | Significado biológico | Valor por defecto | Rango plausible | Fuente |
|---|---|---|---|---|
| $\mu_{max}$ | Velocidad máxima de crecimiento metabólico | 1.0 | (0, 5] | Supuesto de diseño (escala relativa) |
| $K_s$ | Avidad por el recurso ($\mu=\mu_{max}/2$ en $S=K_s$) | 0.5 | (0, 5] | Monod 1949 (concepto); valor = supuesto |
| $Y_{E/S}$ | Energía retenida por recurso consumido | 0.35 | (0, 1] | Eficiencia aerobia ~30–35% (doc 04) |
| $Y_{W/S}$ | Residuo generado por recurso consumido | 1.0 | (0, 2] | Supuesto de diseño ($CO_2$ por glucosa) |
| $m$ | Gasto basal de mantenimiento | 0.05 | [0, 1] | Doc 04; valor = supuesto |
| $\delta$ | Eliminación/dilución del residuo | 0.02 | [0, 1] | Supuesto de diseño |
| $E_{div}$ | Umbral de división | 2.0 | > $E_{min}$ | Doc 06; valor = supuesto |
| $E_{min}$ | Umbral de muerte por hambre | 0.05 | (0, 1) | Doc 07; valor = supuesto |
| $W_{toxic}$ | Umbral de toxicidad | → | → | Doc 07/08; candidato a mutable |
| $S_0$, $W_0$ | Condiciones iniciales del medio | 5.0, 0.0 | ≥ 0 | Experimental |

### Lecturas
- **Monod equation**: https://en.wikipedia.org/wiki/Monod_equation
- **Ecuaciones diferenciales y método de Euler/RK4**: cualquier texto introductorio; p. ej. [Wikipedia: Runge–Kutta methods](https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods). En Python: `scipy.integrate.solve_ivp`.
- **Logistic growth** (crecimiento con capacidad limitada): https://en.wikipedia.org/wiki/Logistic_function — base del crecimiento poblacional de la fase 2.

### Validación
1. Recurso ilimitado → crecimiento exponencial hasta el umbral de división.
2. Recurso agotado → declive energético y muerte.
3. Residuo muy alto → muerte antes por toxicidad que por hambre.

---

## Fase 2 — Población y entorno (modelo de agentes)

**Objetivo:** escalar de 1 a N células compitiendo por un recurso compartido, con residuo global (contaminación del medio).

### Modelo
- **Crecimiento logístico** de la población $N$ con tasa dependiente de Monod, frenado por la capacidad de carga $K_{car}$ y mortalidad dependiente del residuo:

  $$\frac{dN}{dt} = \mu(S)\left(1 - \frac{N}{K_{car}}\right)N - \mu_{death}(W)\,N$$

- Recurso con aporte/reposición (tipo **quimiosostat**): $S' = D(S_{in} - S) - \frac{1}{Y_{E/S}}\mu(S)N$.
- **Agent-based:** cada célula es un agente con su propio estado (herencia de la fase 1); el medio es una tabla global. Alternativa espacial: rejilla 2D discretizada.

### Lecturas
- **Agent-based model**: https://en.wikipedia.org/wiki/Agent-based_model
- **Capacidad de carga** (notación: $K_{car}$ = capacidad de carga de la población; $K_s$ = constante de Monod; nunca usar $K$ a secas): https://en.wikipedia.org/wiki/Logistic_function
- **Modelo Lotka-Volterra / quimiosostat (quimiostat):** https://en.wikipedia.org/wiki/Chemostat
- **CompuCell3D** — framework open-source (C++/Python) para modelos agent-based multicelulares basado en el **Cellular Potts Model**; diseñado para no expertos y con tutoriales incluidos (uno de ellos es literalmente "célula que come y se divide"): [https://compucell3d.org/](https://compucell3d.org/) · [GitHub](https://github.com/CompuCell3D/CompuCell3D)
- **Cellular Potts Model** (física de tejidos, para la fase 4): [https://en.wikipedia.org/wiki/Cellular_Potts_model](https://en.wikipedia.org/wiki/Cellular_Potts_model) · Glazier & Graner, *Simulation of the differential adhesion driven rearrangement of biological cells*, Phys. Rev. E 47, 2128 (1993): https://journals.aps.org/pre/abstract/10.1103/PhysRevE.47.2128
- **A novel scalable high performance diffusion solver for multiscale cell simulations** (arXiv:2602.05017) — para entender el estado del arte y por qué NO hay que empezar por aquí: https://arxiv.org/abs/2602.05017

### Entregable
Simulación con fenómenos emergentes: ciclos de auge-caída (auge por recurso, colapso por residuo/agotamiento), competencia, efecto fundador.

---

## Fase 3 — Reproducción y mutación

**Objetivo:** división real con reparto de recursos y **mutación estocástica de parámetros**.

### Modelo
- **División binaria:** al superar $E_{div}$, la célula hija hereda una perturbación de los parámetros $(\theta_i)$ de la madre.
- **Mutación** con probabilidad $p_m$ por división y por parámetro:

  $$\theta_i' = \theta_i + \varepsilon, \qquad \varepsilon \sim \mathcal{N}(0, \sigma^2)$$

- Parámetros mutables típicos: $\mu_{max}$ (eficiencia metabólica), $K_s$ (afinidad por el recurso), umbral de división, tolerancia al residuo, tamaño.
- **Trade-off evolutivo:** con recurso abundante gana la célula "rápida"; con recurso escaso, la "eficiente". La mutación permite observar adaptación/deriva.

### Lecturas
- **Mutación / tasa de mutación**: https://en.wikipedia.org/wiki/Mutation
- **Algoritmos evolutivos (para inspiración en la mecánica):** https://en.wikipedia.org/wiki/Evolutionary_algorithm
- **Fitness landscape / adaptación:** https://en.wikipedia.org/wiki/Fitness_landscape
- NetLogo Models Library — decenas de modelos de evolución celular y poblaciones ya implementados y documentados, ideales para comparar: https://ccl.northwestern.edu/netlogo/models/ (buscar "artificial life", "mutation")

### Entregable
Experimento sistemático: variar $p_m$ y $\sigma$, medir supervivencia MEDIA y adaptabilidad de la población. Gráficos tasa de mutación vs. éxito.

---

## Fase 4 — Espacio, tejidos y especialización celular

**Objetivo:** pasar de población bien mezclado a entorno espacial (rejilla 2D o Potts), y definir "tipos" celulares como conjuntos de parámetros con **trade-offs**.

### Modelo
- **Espacio:** cada célula ocupa celdas de una rejilla; el nutriente y el residuo difunden (difusión tipo ecuación de calor / Fick).
- **Especialización:** cada tipo celular = un perfil de parámetros:

  | Tipo | Perfil simulado |
  |---|---|
  | Genérica (equilibrio) | valores por defecto |
  | "Muscular" | alta demanda energética, alta tolerancia a residuo (ej. lactato) |
  | "Neurona" | alta inversión en señalización, nula división |
  | "Epitelial" | división rápida, alta dependencia de recurso |

- La especialización se implementa como **restricciones al espacio de parámetros mutables** (una célula especializada no puede mutar hacia otro perfil sin coste de viabilidad).

### Lecturas
- **Ecuación de difusión:** https://en.wikipedia.org/wiki/Diffusion_equation
- **Cellular Potts Models** (ver Fase 2) — la vía recomendada si se quiere realismo de tejidos sin escribir la física desde cero.
- **Histología / tipos celulares** (OpenStax *Anatomy and Physiology*, gratuito, con edición en español): https://openstax.org/details/books/anatomy-and-physiology-2e
- **Differentiation (diferenciación celular):** https://en.wikipedia.org/wiki/Cellular_differentiation
- **Proyecto E-Cell** (e-cell.org) — referencia histórica en whole-cell simulation; útil como lista de referencias cruzadas de cómo otros descomponen las funciones celulares en entidades simulables.
- **PhysiML / CellML — Markup Language estándar para modelos celulares:** https://en.wikipedia.org/wiki/CellML — si en el futuro se quiere interoperar con modelos biológicos publicados (BioModels: https://www.ebi.ac.uk/biomodels/).

### Entregable
Simulación espacial donde distintos linajes celulares compiten/colonizan el terreno, con diferenciación opcional (una célula genérica puede "especializarse" cambiando su perfil a costa de velocidad de división).

---

## Decisiones técnicas transversales

| Decisión | Recomendación | Motivo |
|---|---|---|
| Lenguaje | **Python** (numpy/matplotlib; scipy para EDOs; opcionalmente Pygame o Plotly/dash para visualización) | Ecosistema científico; CompuCell3D también se scripta en Python |
| Validación | Tests por invariante (conservación de energía/materia, casos límite) + comparación con soluciones analíticas (Monod, logística) | Detectar errores de modelización, no solo de código |
| Reproducción | Git desde el día 1 (repositorio inicializado en la raíz del proyecto; el remote en GitHub está pendiente) | El modelo evoluciona por fases; conviene historial |
| Documentación | Papers y parámetros con fuente citada en el propio código | El proyecto es semi-experimental: separar "hecho biológico" de "supuesto de diseño" |

## Criterios de avance entre fases

- **0 → 1:** especificación de célula genérica revisada y acordada.
- **1 → 2:** las 3 validaciones de la fase 1 pasan sin ajustes ad-hoc.
- **2 → 3:** la población muestra dinámica estable o ciclos explicables con el modelo.
- **3 → 4:** la mutación produce adaptación medible (mejora de fitness en al menos un régimen de recurso).
- **4 (final):** tipos celulares especializados con comportamientos visiblemente distintos y estables.