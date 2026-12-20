> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 01 — El modelo EDO de una célula

Este documento traduce a ecuaciones la especificación de la célula genérica ([09-celula-generic.md](../biologia/09-celula-generic.md)) y es la base matemática de la Fase 1 del [plan](../../plan.md): **una sola célula, tres variables de estado, sin espacio**. Es el modelo mínimo viable: si algo falla aquí, nada de lo complejo (población, mutación, tejidos) se sostiene.

## Las variables de estado

La célula se resume en tres cantidades continuas que cambian con el tiempo:

| Variable | Significado | Inspiración biológica |
|---|---|---|
| $E$ | Energía disponible (ATP "batería") | Doc [04](../biologia/04-metabolismo-y-energia.md): el ATP es la moneda energética |
| $S$ | Recurso (nutriente) en el medio que la célula absorbe | Doc [03](../biologia/03-membrana-y-transporte.md): entrada por transporte |
| $W$ | Residuo acumulado en el medio | Doc [07](../biologia/07-homeostasis-y-muerte-celular.md): la toxicidad limita la vida |

Todo es **adimensional**: trabajamos con cantidades relativas (unidades arbitrarias), no con microgramos ni micrómetros. Eso permite que los parámetros se comparen entre sí ($Y_{E/S}$ es una fracción, $K_s$ está en la misma escala que $S$) sin atarse a unidades físicas que no vamos a medir.

## Las ecuaciones

### 1. Absorción: cinética de Monod

La célula absorbe recurso a una tasa que crece con $S$ pero **se satura** (los transportadores de la membrana son finitos, doc 03). La forma canónica es la ecuación de Monod:

$$\mu(S) = \mu_{max}\,\frac{S}{K_s + S}$$

- $S \to 0$: $\mu \to 0$ (sin comida no se crece).
- $S \to \infty$: $\mu \to \mu_{max}$ (saturación).
- $S = K_s$: $\mu = \mu_{max}/2$ (definición de $K_s$: "afinidad" por el recurso).

![La cinética de Monod se satura](../imagenes/M00-cinetica-monod.png)

### 2. Balance energético

La energía cambia por **lo que se asimila menos lo que se gasta**:

$$\frac{dE}{dt} = \underbrace{Y_{E/S}\,\mu(S)\,E}_{\text{asimilación}} \;-\; \underbrace{m\,E}_{\text{mantenimiento}}$$

- $Y_{E/S}$: energía retenida por unidad de recurso consumido (fracción; en aerobiosis real ~0,3–0,35, doc 04).
- $m$: gasto basal de mantenimiento (sobrevivir sin crecer: reparar, mantener gradientes).
- En Fase 1 no hay biomasa explícita, así que el mantenimiento se aproxima como $m\,E$; el doc 09 especifica que la forma correcta cuando exista biomasa $B$ es $m\,B$.

### 3. Consumo de recurso

Lo que la célula asimila viene del medio. El recurso se consume proporcionalmente al flujo metabólico, acoplado por la relación estequiométrica $1/Y_{E/S}$:

$$\frac{dS}{dt} = -\,\frac{1}{Y_{E/S}}\,\mu(S)\,E$$

Esta ecuación **cierra el sistema**: sin ella el caso "recurso agotado" no es formulable (era el hueco que corregimos en la auditoría del plan).

### 4. Residuo proporcional al consumo

Por cada unidad de recurso consumida se genera residuo ($Y_{W/S}$ residuos por unidad de recurso) y el medio lo elimina/diluye a tasa $\delta$:

$$\frac{dW}{dt} = \underbrace{\frac{Y_{W/S}}{Y_{E/S}}\,\mu(S)\,E}_{\text{producción}} \;-\; \underbrace{\delta\,W}_{\text{eliminación}}$$

### El sistema completo

$$\begin{aligned}
\frac{dE}{dt} &= Y_{E/S}\,\mu(S)\,E - m\,E \\
\frac{dS}{dt} &= -\,\frac{1}{Y_{E/S}}\,\mu(S)\,E \\
\frac{dW}{dt} &= \frac{Y_{W/S}}{Y_{E/S}}\,\mu(S)\,E - \delta\,W \\
\mu(S) &= \mu_{max}\,\frac{S}{K_s + S}
\end{aligned}$$

Tres variables de estado ($E$, $S$, $W$), un solo acoplamiento no lineal (Monod) y seis parámetros. **Nada más**: todo lo que se añada después debe justificarse con biología o con datos (ciclo de modelización del doc [00](00-introduccion-modelizacion.md)).

![Sistema de EDO de una célula: flujos entre medio, energía y residuo](../imagenes/M01-sistema-ode.png)

## Eventos: división y muerte

Las EDO describen la deriva continua; la célula genérica también tiene **transiciones discretas** (máquina de estados del doc 09):

- **División**: si $E > E_{div}$, la célula se divide. En Fase 1 la división es un **evento puntual**: se reparte la energía y se reinicia el estado; la división real con hijas emergentes (y sus parámetros heredados) llega en Fase 3.
- **Muerte por hambre**: si $E < E_{min}$, la célula muere (no puede pagar el mantenimiento).
- **Muerte por toxicidad**: si $W > W_{toxic}$, el residuo del medio la mata antes que el hambre.

Estas reglas se implementan como comprobaciones tras cada paso de integración (no como parte de las EDO), porque son cambios de estado, no tasas continuas.

## Los parámetros (tabla exigida por el doc 00)

Valores por defecto y rangos plausibles (adimensionales; `→` = pendiente de calibrar):

| Parámetro | Significado | Default | Rango | Fuente |
|---|---|---|---|---|
| $\mu_{max}$ | Velocidad máxima de crecimiento | 1.0 | (0, 5] | Supuesto de diseño |
| $K_s$ | Concentración a la que $\mu$ es la mitad de la máxima | 0.5 | (0, 5] | Monod 1949 (concepto) |
| $Y_{E/S}$ | Energía retenida por recurso | 0.35 | (0, 1] | Eficiencia aerobia ~30–35% (doc 04) |
| $Y_{W/S}$ | Residuo generado por recurso | 1.0 | (0, 2] | Supuesto de diseño |
| $m$ | Mantenimiento basal | 0.05 | [0, 1] | Doc 04; valor = supuesto |
| $\delta$ | Eliminación del residuo | 0.02 | [0, 1] | Supuesto de diseño |
| $E_{div}$ | Umbral de división | 2.0 | > $E_{min}$ | Doc 06; valor = supuesto |
| $E_{min}$ | Umbral de muerte por hambre | 0.05 | (0, 1) | Doc 07; valor = supuesto |
| $W_{toxic}$ | Umbral de toxicidad | → | → | Doc 07; candidato a mutable (Fase 3) |
| $S_0$, $W_0$ | Condiciones iniciales del medio | 5.0, 0.0 | ≥ 0 | Experimental |

Cada parámetro documentado con su fuente separa **hecho biológico** de **decisión nuestra** — es lo que hace defendible el modelo.

## Dinámica esperada (antes de simular)

Analíticamente se pueden predecir los regímenes que la simulación debe reproducir (validación de la Fase 1):

1. **Recurso ilimitado** ($S \gg K_s$): $\mu \approx \mu_{max}$, luego $dE/dt \approx (\mu_{max}Y_{E/S} - m)E$ → **crecimiento exponencial** hasta el umbral de división.
2. **Recurso agotado** ($S \to 0$): asimilación → 0 y el mantenimiento drena $E$ → **declive energético y muerte por hambre** (con $S$ pequeña pero no nula, el sistema tiende a un equilibrio sin crecimiento).
3. **Residuo acumulado**: con $\delta$ pequeño, $W$ crece hasta matar por toxicidad **antes** que el hambre si $W_{toxic}$ es bajo → caso de prueba con $S$ abundante y $\delta$ ínfimo.

Si la simulación no reproduce estos tres comportamientos con los defaults de la tabla, el error está en el modelo o en el código (verificación de los tres niveles del doc 00).

## Integración numérica

Las EDO no tienen solución cerrada general (Monod las hace no lineales), así que se integran numéricamente:

- **Euler explícito**: $X_{t+dt} = X_t + f(X_t)\,dt$ — ideal para aprender, pero se vuelve inestable con $dt$ grande (sobre todo con Monod cuando $\mu_{max}$ es alto).
- **RK4**: el estándar; 4 evaluaciones de la derivada por paso, mucha precisión con $dt$ moderado.
- **`scipy.integrate.solve_ivp`**: producción; método adaptativo (RK45 por defecto) y manejo de eventos (perfecto para división/muerte discretas).

Regla práctica del doc 00: **verificar contra soluciones analíticas** cuando existan (p. ej. con $S$ fija, $E$ decae exponencialmente a tasa $m$; con $S$ grande y $W$ ignorado, $E$ crece exponencialmente) y hacer un test de conservación: lo que sale de $S$ debe entrar en $E$ (menos mantenimiento) y en $W$ (menos eliminación).

## Para la simulación

1. **Estado**: estructura de datos de la célula = $(E, S, W)$ + umbral $E_{div}$/$E_{min}$/$W_{toxic}$ + parámetros $\theta$.
2. **Integrador**: empezar con Euler + $dt$ pequeño para entender, migrar a `solve_ivp` con eventos para división/muerte.
3. **Tests obligatorios** (los 3 de validación de la Fase 1): crecimiento exponencial con recurso ilimitado; muerte por hambre con recurso agotado; muerte por toxicidad con residuo alto.
4. **Siguientes pasos del plan**: la Fase 2 escala esto a población $N$ + recurso compartido (doc [02](02-poblacion-y-entorno.md)); la Fase 3 añade división real y mutación (doc [03](03-reproduccion-y-mutacion.md)).

## Fuentes

- Monod, J. (1949). *The growth of bacterial cultures*. Annual Review of Microbiology 3 — el origen de la cinética de saturación; descripción en [Wikipedia: Monod equation](https://en.wikipedia.org/wiki/Monod_equation).
- [00 — Introducción a la modelización](00-introduccion-modelizacion.md) (ciclo de modelización, validación en tres niveles, documentación de parámetros).
- [09-celula-generic.md](../biologia/09-celula-generic.md) (especificación y pseudo-código de la célula genérica).
- SciPy: [solve_ivp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html).
- Gelens et al., *Simulating is not always understanding* — [arXiv:2608.06998](https://arxiv.org/abs/2608.06998) (modelos mínimos y jerarquías).