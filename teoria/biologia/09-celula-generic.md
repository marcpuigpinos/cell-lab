> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 09 — La célula genérica: síntesis y especificación

Este documento une los ocho anteriores en **una sola definición**: la célula que vamos a simular. Es el entregable de la Fase 0 del [plan](../../plan.md) y el contrato entre biología y código.

## Resumen de funciones vitales (docs 01–08)

| Función | Biología | Modelo |
|---|---|---|
| Alimentarse | Transporte de membrana (doc 03) + metabolismo (doc 04) | Tasa de absorción de nutriente dependiente de la concentración externa, con coste de ATP |
| Vivir | Balance anabolismo/catabolismo (doc 04) | Presupuesto energético continuo: ingreso − mantenimiento − crecimiento |
| Crecer | Acumulación de biomasa en G1 (doc 06) | Biomasa que aumenta con el excedente energético |
| Reproducirse | Ciclo celular + mitosis + citocinesis (doc 06) | División condicional al superar umbral energético; 2 hijas |
| Heredar | Copiar ADN (doc 05) | Copia del vector de parámetros θ |
| Mutar | Errores de replicación (doc 08) | Perturbación gaussiana con probabilidad $p_m$ |
| Regular | Homeostasis (doc 07) | Prioridad mantenimiento > crecimiento; umbrales |
| Morir | Apoptosis/necrosis (doc 07) | Muerte por hambre/toxina; reciclaje al medio |

## Estados de la célula

```text
                    ┌─────────────┐  energía ≥ E_div y B ≥ B_min   ┌────────────┐
        ┌──────────►│   CRECE     │ ─────────────────────────────► │ SE DIVIDE  │
        │           └─────────────┘                                └────────────┘
        │ energía recuperada (absorbe / autofagia)                        │
        │                                                                 │ 2 hijas
        │                                                                 ▼
  ┌──────────┐  energía < E_min                        θ heredado ± mutación → vuelven a CRECE
  │ HAMBRE   │  sostenida                              ┌──────────────────────────┐
  └──────────┘ ─────────────────────────────────────► │ MUERE (apoptosis/necrosis)│
        ▲                                             └──────────────────────────┘
        │  estrés ambiental: W ≥ W_toxic frena el metabolismo y empuja hacia la muerte
        └───────────────────────────────────────────────────────────────▲
```

Flujo: **CRECE → SE DIVIDE → (hijas) CRECE**; desde CRECE se cae a HAMBRE si el ingreso no cubre el mantenimiento, y HAMBRE → MUERE si la energía baja de $E_{min}$ de forma sostenida. El residuo alto ($W \ge W_{toxic}$) actúa como estrés que acelera la caída hacia la muerte.

Estados posibles por instante: **creciendo**, **hambrienta** (gasta reservas), **en división** (evento puntual), **muerta**.

![Máquina de estados de la célula genérica: crecer, dividirse, pasar hambre o morir](../imagenes/09-estados-celula-generic.png)

## Variables de estado (lo que la célula "lleva encima")

| Variable | Significado | Doc origen |
|---|---|---|
| $E$ — energía | ATP disponible (presupuesto vital) | 04 |
| $B$ — biomasa | masa estructural; crece y se reparte al dividir | 02, 06 |
| $\theta$ — genoma | vector de parámetros heredables: $\mu_{max}$, $K_s$, $Y$, $E_{div}$, $W_{toxic}$ | 05, 08 |
| edad / nº divisiones | (opcional) para senescencia futura | 06 |

## Variables del entorno (compartidas)

| Variable | Significado |
|---|---|
| $S$ — nutriente | recurso en el medio; la célula lo absorbe y lo consume |
| $W$ — residuo | subproducto metabólico; se acumula y es tóxico |

## Especificación formal (pseudo-código)

```text
por cada célula en cada paso de tiempo dt:
  1. ABSORBER:      ingestar = V_max · S/(K_s + S) · dt        (Monod, docs 03/04)
                      if ingestar > S: limitar a S             (no absorber más recurso del que hay)
                    S -= ingestar                                (el medio pierde el recurso absorbido)
                    E += ingestar · Y_E/S                        (rendimiento energético, doc 04)
                    W += ingestar · Y_W/S                        (residuo, doc 04)
  2. MANTENIMIENTO: E -= m · B · dt                             (gasto basal, doc 04/07)
  3. CRECER:        if E > umbral_de_seguridad:
                      d = min(excedente · Y_B/S, espacio_libre)  (Y_B/S: recurso convertido en biomasa)
                      B += d;  E -= d · Y_B/E                    (construir biomasa cuesta energía)
  4. DIVIDIR:       if E ≥ E_div y B ≥ B_min:
                      repartir E y B entre 2 hijas (+ ruido opcional)
                      θ_hija = θ + perturbación(p_m, σ)         (doc 08)
                      las hijas entran en estado "creciendo"
  5. MORIR:         if E < E_min sostenido o W ≥ W_toxic:
                      apoptosis → biomasa vuelve al medio
                      (necrosis → biomasa vuelve como residuo extra)  (doc 07)
```

Notación (evita símbolos reutilizados): $V_{max}$ = tasa máxima de **absorción** por célula (distinta de $\mu_{max}$, la tasa máxima de crecimiento del plan); $Y_{E/S}$, $Y_{W/S}$, $Y_{B/S}$ = rendimientos de energía, residuo y biomasa respecto del recurso; $Y_{B/E}$ = coste energético de la biomasa. El plan usa $\mu(S)$ como tasa **específica** (por unidad de masa); aquí el pseudocódigo es por célula individual, por eso usa $V_{max}$. Al escribir la EDO de Fase 1 hay que unificar: $\mu(S)$ multiplicando a la biomasa, no a la célula entera.

Notas:

- El mantenimiento tiene prioridad: con poca energía, la célula come su propia biomasa (autofagia, doc 07) antes de morir.
- Aquí el mantenimiento es $m \cdot B$ (proporcional a la biomasa, como pide el doc 04). En el modelo mínimo de Fase 1 del [plan](../../plan.md), que aún no incluye $B$ explícitamente, se aproxima como $m \cdot E$.
- La división **no** está garantizada: requiere un umbral y biomasa; de ahí sale la mortalidad infantil emergente.
- No hay "fitness" explícita: la bondad de $\theta$ la decide el entorno (doc 08).

## Supuestos de diseño (lo que ignoramos deliberadamente)

| Simplificación | Justificación |
|---|---|
| Sin oxígeno explícito | todo metabolismo es "aerobio"; el O₂ se funde en el recurso S |
| Sin ADN/bases simuladas | θ juega el papel del genotipo (decisión T2, doc 05) |
| Sin mitocondrias orgánulo a orgánulo | las mitocondrias son solo la "fábrica de ATP" agregada |
| Sin senescencia | límite de divisiones desactivado al principio |
| Sin reproducción sexual | asexual + mutación: modelo mínimo (doc 08) |
| Continuo sin unidades físicas | relaciones relativas, no micrómetros |

## Preguntas abiertas (para decidir al modelizar)

1. ¿El entorno es un *tank* bien mezclado (Fase 2) o una rejilla espacial (Fase 4)? → afecta a dónde "llega" el residuo.
2. ¿Ruido estocástico en la absorción y el reparto (probabilístico) o determinista (EDO)? → empezar determinista, añadir ruido en Fase 3.
3. ¿Tamaño de paso $dt$ fijo o adaptativo? → fijo y pequeño al principio.

## Fuentes

- Síntesis de los docs 01–08 (mismas fuentes citadas allí).
- CompuCell3D tutorials (cell division / chemotaxis): modelo de referencia del mismo concepto ya implementado — [compucell3d.org](https://compucell3d.org/)