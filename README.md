# Simulador de procesos celulares

Proyecto para simular células vivas: cómo se alimentan, qué residuos generan, cómo se reproducen y con qué probabilidad mutan. Se parte de una **célula genérica** (cuya única función es "vivir") y se especializa después por tipos celulares.

## Cómo está organizado

| Ruta | Qué contiene |
|---|---|
| [journal.md](journal.md) | **Leer primero**: contexto, decisiones vigentes y siguiente paso |
| [plan.md](plan.md) | Plan completo en 5 fases (0–4), con modelos, validaciones y lecturas |
| [teoria/](teoria/) | Documentación teórica: `biologia/` (01–09) y `modelizacion/` (00) |

## Estado

Fase 0 completada (especificación de la célula genérica en [teoria/biologia/09-celula-generic.md](teoria/biologia/09-celula-generic.md)). Siguiente paso: Fase 1, modelo EDO de una célula en Python (numpy/matplotlib + scipy) con las 3 validaciones del plan.

## Requisitos previstos

Python 3 con `numpy`, `matplotlib` y `scipy` (la visualización espacial llegará después con Pygame o Plotly).
