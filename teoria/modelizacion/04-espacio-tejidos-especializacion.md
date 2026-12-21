> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 04 — Espacio, tejidos y especialización

Este documento da el último salto del plan: de una población bien mezclada (doc 02) a un **entorno espacial** con difusión de recurso y residuo, y de células idénticas a **tipos celulares** con perfiles de parámetros y trade-offs. Es la Fase 4 del [plan](../../plan.md) y la puerta a los tejidos.

## El fin del "vaso bien agitado"

En los docs 01–03 el medio era un tanque perfectamente mezclado: todo el recurso estaba en todas partes a la vez. En la realidad, el nutriente **difunde** desde donde está concentrado, y el residuo se acumula alrededor de quien lo produce. Las consecuencias son profundas:

- Una célula en el centro de un recurso abundante come más que una en el borde.
- El residuo de una célula **envenena a sus vecinas**, no a todo el mundo por igual.
- Aparece la **forma del espacio**: bordes, gradientes, refugios. Competir deja de ser solo por velocidad y pasa a ser también por **posición**.

![Espacio, difusión y perfiles celulares sobre la rejilla](../imagenes/M04-espacio-difusion.png)

## Difusión: la ecuación del calor

El recurso y el residuo se propagan por **difusión**, regida por la ecuación del calor (Fick):

$$\frac{\partial C}{\partial t} = D_C\,\nabla^2 C$$

- $C$: concentración del químico (recurso o residuo) en cada punto del espacio.
- $D_C$: coeficiente de difusión (qué rápido se esparce).
- $\nabla^2 C$: "cuánto se desvía cada punto del promedio de sus vecinos" — si un punto está más cargado que su entorno, pierde; si está menos, gana. La difusión **aplana gradientes**.

En una rejilla 2D discreta (cada célula ocupa celdas), esto se implementa como un promedio ponderado de las celdas vecinas en cada paso. Es la misma ecuación que describe cómo se enfría el café: lo que cambia es la escala y que ahora el recurso lo **consumen** las células y el residuo lo **producen**.

### Acoplamiento biología-espacio

Cada célula, en cada paso:

1. **Consume** recurso local (Monod, doc 01) → le baja la concentración en su celda.
2. **Produce** residuo local → le sube la concentración en su celda.
3. **Difunde** el medio: recurso y residuo se redistribuyen entre celdas vecinas.
4. **Crece/muere/divide** según su estado local (herencia de los docs 01–03).

El resultado es un sistema **reacción-difusión**: reacción (las ecuaciones de la célula) + difusión (el espacio). Es el marco estándar de la morfogénesis y la ecología espacial.

## Especialización: tipos como perfiles de parámetros

La decisión clave del plan (D5 del journal): **no hay código distinto por tipo celular**. Un tipo celular es un **perfil de parámetros** — una forma de restringir el espacio de $\theta$:

| Tipo | Perfil simulado | trade-off |
|---|---|---|
| **Genérica** (equilibrio) | Valores por defecto del doc 01 | Sin ventaja ni coste: término medio |
| **"Muscular"** | Alta demanda energética, alta tolerancia a residuo (lactato) | Consume mucho, pero tolera su propio residuo |
| **"Neurona"** | Alta inversión en señalización, división nula | No se reproduce: invierte en "pensar" |
| **"Epitelial"** | División rápida, alta dependencia de recurso | Se multiplica deprisa pero es frágil |

![Cuatro tipos celulares como morfologías distintas: genérica, muscular, neurona y epitelial](../imagenes/M04-tipos-celulares.png)

Implementación: cada tipo es una **restricción al espacio de mutación**. Una célula "muscular" no puede mutar hacia un perfil "neuronal" sin pagar un coste de viabilidad (su $\theta$ queda acotado a la región del perfil). Así la diferenciación **emerge** de la dinámica de parámetros, no de un `if tipo == ...` esparcido por el motor.

Por qué esto es potente: un mismo motor simula tejidos enteros, y "tipar" una célula = restringir su espacio de parámetros. La especialización deja de ser código y pasa a ser **datos** (un perfil más).

## Cellular Potts: la vía para tejidos realistas

Si se quiere física de tejidos de verdad (células que se deforman, se adhieren, se reordenan), el framework recomendado es el **Cellular Potts Model** (CPM), vía [CompuCell3D](https://compucell3d.org/):

- Cada célula ocupa un conjunto de celdas de una rejilla y "pertenece" a un tipo.
- La dinámica minimiza una **función de energía** (adhesiones, tensiones de membrana, volumen) con un algoritmo de Monte Carlo (flip de celdas con probabilidad según el cambio de energía).
- Está escrito en C++ pero se **scripta en Python** — encaja con la decisión D4 del proyecto.

Glazier & Graner (1993) fundaron el modelo; CompuCell3D trae tutoriales incluidos (uno es literalmente "célula que come y se divide"). **No empezar por aquí**: el CPM es potente pero difícil de depurar; primero se consolida la rejilla propia con difusión simple (arriba) y se evalúa CPM si se necesita realismo de tejidos (decisión D6 del journal).

## Para la simulación

1. **Espacio**: rejilla 2D (p.ej. $100\times100$ celdas) con mapas de concentración para recurso y residuo; cada célula ocupa una celda y consume/produce en ella.
2. **Difusión**: en cada paso, reemplazar la concentración de cada celda por una mezcla ponderada consigo misma y sus vecinas (peso = coeficiente de difusión $D_C$).
3. **Perfiles celulares**: tabla de perfiles de parámetros (genérica/muscular/neuronal/epitelial) que **restringen** los rangos de mutación de cada tipo.
4. **Entregable de la fase**: linajes que compiten/colonizan el terreno, con diferenciación opcional (una célula genérica que "se especializa" cambiando de perfil a costa de velocidad de división).
5. **Criterio final del plan**: tipos celulares especializados con comportamientos visiblemente distintos y estables.

## Fuentes

- [Diffusion equation](https://en.wikipedia.org/wiki/Diffusion_equation) — la ecuación del calor y su aplicación a la concentración.
- [Cellular Potts model](https://en.wikipedia.org/wiki/Cellular_Potts_model) y Glazier & Graner, *Phys. Rev. E* 47, 2128 (1993).
- [CompuCell3D](https://compucell3d.org/) — framework CPM open-source, scriptable en Python.
- [Cellular differentiation](https://en.wikipedia.org/wiki/Cellular_differentiation) y OpenStax *Anatomy and Physiology 2e* (histología/tipos celulares).
- [02-poblacion-y-entorno.md](02-poblacion-y-entorno.md) y [03-reproduccion-y-mutacion.md](03-reproduccion-y-mutacion.md) (de qué se construye esta fase).