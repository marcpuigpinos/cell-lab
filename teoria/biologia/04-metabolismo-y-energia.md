> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 04 — Metabolismo y energía

El metabolismo es **todo** lo químico que la célula hace para mantenerse vivo. Es el corazón de la simulación: es lo que convierte "comida" en "vida" (y en basura).

## Dos caras

| | Definición | Ejemplo |
|---|---|---|
| **Anabolismo** | Construir moléculas complejas (gasta ATP) | síntesis de proteínas, crecimiento |
| **Catabolismo** | Degradar moléculas (libera ATP) | degradar glucosa |

La célula vive del **balance entre ambas**: come (catabolismo) para construir y reparar (anabolismo).

## El ATP: la moneda energética

- Molécula de 3 fosfatos; al romper el enlace terminal (ATP → ADP + fosfato) libera ~30,6 kJ/mol utilizables.
- No es almacenamiento a largo plazo (eso es glucógeno/lípidos), es **efectivo inmediato**: cada reacción que "cuesta" se paga con ATP.
- Una célula humana consume y regenera aproximadamente **su propio peso en ATP al día** → el reciclaje constante es vital.

Consecuencia para el modelo: la energía es un **presupuesto continuo** con ingresos (absorción de nutriente) y gastos (mantenimiento + construcción + transporte activo).

## La ruta de la glucosa (esquema simplificado)

```
Glucosa ──glucólisis──► Piruvato ──[con O₂]──► Ciclo de Krebs ──► cadena respiratoria
   │                        │                                              │
   │ ATP neto: 2            │ NADH/FADH₂ (electrones de alta energía)     │ ~26-28 ATP (total: ~30-32)
   ▼                        └──────────────────────────────────────────────┘
Lactato (sin O₂: solo 2 ATP, pero rápido)              Residuos: CO₂ + H₂O
```

Puntos esenciales para la simulación:

1. **Rendimiento**: de 1 glucosa se obtienen ~30–32 ATP con oxígeno (aerobio) o solo 2 sin oxígeno (fermentación). *Nosotros asumiremos siempre aerobio (lo simplificamos).*
2. **Residuos**: la oxidación de glucosa produce CO₂ y agua; el CO₂ es el candidato natural a "residuo" del simulador. (La fermentación produciría lactato, otro tipo de residuo; lo guardamos para células especializadas futuras.)
3. **El oxígeno** es co-protagonista del balance; para la célula genérica lo fundiremos dentro del "recurso" o lo ignoramos.

## La ecuación global (la que vale la pena memorizar)

$$\underbrace{C_6H_{12}O_6}_{\text{glucosa}} + 6\,O_2 \;\longrightarrow\; 6\,CO_2 + 6\,H_2O + \text{energía (ATP + calor)}$$

Es literalmente "comer y eliminar residuos": entra materia concentrada (glucosa + O₂), sale materia dispersa y de baja energía (CO₂ + H₂O) + energía útil. **El desorden generado (entropía) es el residuo.**

## Mantenimiento vs. crecimiento

No toda la energía producida va a crecer:

- **Mantenimiento basal**: reparar proteínas, bombas de membrana, mantener el citosqueleto. Es un gasto continuo proporcional a la biomasa existente. Si no se cubre → la célula "se mantiene viva" pero no crece; si se agota → muerte.
- **Crecimiento**: lo que sobra se convierte en biomasa nueva (más orgánulos, más membrana).
- **Reserva**: en condiciones reales hay almacenamiento (glucógeno, lípidos); para la célula genérica bastará un pequeño colchón de energía.

Este reparto (ingreso − mantenimiento − crecimiento + reserva) es exactamente el esqueleto matemático de la Fase 1.

![Balance energético de la célula: ingresos, gastos y destino del excedente](../imagenes/04-balance-energetico.png)

## Eficiencia: un número importante

La conversión de energía química de la glucosa en ATP tiene una eficiencia de ~30–35% (≈30–32 ATP × 30,5 kJ/mol, frente a los ~2.870 kJ/mol que liberan 6 CO₂ + 6 H₂O desde la glucosa): el resto se pierde como **calor**. Para el modelo: no todo el nutriente absorbido se vuelve biomasa; hay un **rendimiento** $Y < 1$ y una fracción desechada (calor + CO₂).

## Para la simulación

1. **Ingreso**: nutriente absorbido (doc 03) × rendimiento $Y_{biomasa/nutriente}$.
2. **Gasto fijo**: mantenimiento proporcional a la biomasa: $m \cdot B$.
3. **Gasto variable**: construir biomasa y dividir cuesta energía adicional.
4. **Residuo**: producción de CO₂ proporcional al nutriente metabolizado, con constante $Y_{CO2/nutriente}$.
5. **Estados claros**: "hambrienta" (ingreso < mantenimiento) → decremento de E; "saciada" → crecimiento; "saturada" → reserva llena, crecimiento se frena.

Estas cinco reglas son el modelo mínimo de la Fase 1.

## Fuentes

- OpenStax *Biology 2e*, caps. "Cellular Respiration" y "Photosynthesis" (para entender el ciclo completo) — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Respiración celular](https://es.khanacademy.org/science/biology/cellular-respiration)
- Alberts et al., cap. 14 "Energy Transduction: Mitochondria and Chloroplasts" y caps. de metabolismo energético (6ª ed.) — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)