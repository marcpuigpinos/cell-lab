> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 00 — Introducción a la modelización

Este documento abre el bloque de **modelización**: el puente entre la biología de [../biologia/](../biologia/) y el código. La filosofía rectora está en el paper [Simulating is not always understanding (arXiv:2608.06998)](https://arxiv.org/abs/2608.06998): **modelos mínimos, jerarquías explícitas de complejidad y parámetros con sentido biológico**. No "más detalle = mejor": cada detalle debe estar justificado por la biología y por los datos.

## Qué es (y qué no es) un modelo

| Es | No es |
|---|---|
| Una **simplificación deliberada** que conserva los mecanismos que queremos estudiar | Una réplica fiel de todo |
| Un objeto **testeable**: predice y se compara con datos/observaciones | Una decoración visual |
| Una **jerarquía**: modelos más simples dentro de modelos más complejos | Un salto de "célula vacía" a "simulador realista" |

Corolario práctico: si un mecanismo no cambia el comportamiento que nos interesa (p. ej. el citosqueleto para un presupuesto energético), no se modela (ya lo dejamos escrito en [09-celula-generic.md](../biologia/09-celula-generic.md), sección "Supuestos de diseño").

## El ciclo de modelización

```
observación biológica → hipótesis matemática → simulación → comparación → ajuste/rechazo
```

1. **Observación**: algo hace la biología real (la célula absorbe más rápido cuando hay más nutriente, con saturación).
2. **Hipótesis matemática**: se formula como ecuación (cinética de Monod).
3. **Simulación**: se integra numéricamente (Euler/RK4).
4. **Comparación**: se contrasta con el comportamiento esperado/medido (curvas de crecimiento, casos límite).
5. **Ajuste/rechazo**: los parámetros se afinan o la hipótesis se corrige.

Este ciclo se repite por fase. No se avanza de fase sin cerrar el anterior (criterios en [plan.md](../../plan.md)).

![El ciclo de modelización: observar, hipotetizar, simular, comparar y ajustar](../imagenes/M00-ciclo-modelizacion.png)

## Tipos de modelo que usaremos

| Tipo | Qué es | Dónde lo usamos |
|---|---|---|
| **EDO (ecuaciones diferenciales)** | variables continuas que cambian con el tiempo; determinista | Fase 1: una célula |
| **Modelo de medias** | EDO para la población completa (N células) | Fase 2 |
| **Agent-based (ABM)** | cada célula es un agente con estado propio; el todo emerge de las interacciones | Fases 2–4 |
| **Cellular Potts / rejilla** | física de tejidos: células que ocupan celdas y se mueven por mínimos de energía | Fase 4 (opcional, vía CompuCell3D) |

Regla: **subir de tipo solo cuando el anterior ya no explique el fenómeno**. Un EDO de una célula no puede explicar competencia espacial; un Potts no es necesario para entender el presupuesto energético.

## Herramientas matemáticas esenciales

- **Cálculo diferencial**: velocidades de cambio $dX/dt$; pendientes; puntos de equilibrio.
- **EDO y métodos numéricos**: Euler explícito (simple, inestable con pasos grandes), RK4 (estándar), `scipy.integrate.solve_ivp` (producción).
- **Estocasticidad**: variables aleatorias y distribuciones (gaussiana para mutaciones; Poisson para eventos discretos como divisiones/muertes); ruido → deriva genética (doc [08](../biologia/08-mutacion-y-variacion.md)).
- **Análisis de sensibilidad**: ¿cómo cambia el resultado si muevo un parámetro un 10%? Es la primera validación de que un modelo es creíble.

No hace falta dominio avanzado: con bachillerato + numpy/scipy se modela todo lo del plan.

## De la biología a las ecuaciones: ejemplo resuelto

Tomemos la absorción de nutriente (docs [03](../biologia/03-membrana-y-transporte.md) y [04](../biologia/04-metabolismo-y-energia.md)):

1. **Hecho biológico**: la célula absorbe nutriente a una tasa que crece con la concentración externa $S$ pero se **satura** (los transportadores son finitos).
2. **Formas matemáticas candidatas**: lineal ($aS$, no satura), logística en $S$ (no tiene sentido aquí), **Monod** $\mu(S) = \mu_{max}\frac{S}{K_s + S}$ (satura en $\mu_{max}$, crece linealmente en $S$ pequeño, está medida experimentalmente desde 1949).
3. **Elección**: Monod. $K_s$ = concentración a la que la tasa es la mitad de la máxima → medible ("afinidad").
4. **Verificación cualitativa**: $S \to 0 ⇒ \mu \to 0$; $S \to \infty ⇒ \mu \to \mu_{max}$; monótona creciente. ✔

![Cinética de Monod: la tasa de crecimiento se satura al aumentar el recurso](../imagenes/M00-cinetica-monod.png)

Este mismo patrón (hecho → forma → elección → chequeo) se aplica a cada componente del modelo.

## Validación: los tres niveles

1. **Verificación** (¿el código hace lo que dice la ecuación?): tests con casos analíticos (soluciones cerradas), conservación de materia/energía.
2. **Validación** (¿la ecuación describe lo biológico?): reproducir comportamientos conocidos (curvas de Monod, crecimiento logístico, carga mutacional).
3. **Verificación de fenómeno emergente** (¿el modelo completo hace algo interesante y explicuable?): ciclos de auge-caída, adaptación por mutación…

Un modelo que pasa el nivel 1 y falla el 3 suele tener un error de *modelización*, no de código.

## Documentación del modelo

Cada parámetro del simulador llevará:

- **significado biológico** (y doc de teoria/ que lo justifica),
- **valor por defecto** + **rango plausible**,
- **fuente** (paper, datos, o "supuesto de diseño" declarado).

Esto separa "hecho biológico" de "decisión nuestra" y hace el proyecto defendible.

## Siguiente paso

La próxima pieza (Fase 1 del [plan](../../plan.md)) es implementar el modelo EDO de una célula (absorción Monod + mantenimiento + crecimiento + muerte) en Python y pasar sus 3 validaciones. Las ecuaciones concretas ya están bosquejadas en [09-celula-generic.md](../biologia/09-celula-generic.md).

## Lecturas recomendadas

- Gelens et al., *Simulating is not always understanding* — [arXiv:2608.06998](https://arxiv.org/abs/2608.06998)
- Uri Alon, *An Introduction to Systems Biology* (caps. 1–4: motivos y modelización) — el mejor puente biología↔matemáticas
- [Monod equation](https://en.wikipedia.org/wiki/Monod_equation) · [Logistic function](https://en.wikipedia.org/wiki/Logistic_function) · [Runge–Kutta](https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods) · [Agent-based model](https://en.wikipedia.org/wiki/Agent-based_model)
- SciPy tutorial de EDO: [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html)