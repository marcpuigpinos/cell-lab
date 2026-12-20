> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Simulador de procesos celulares

Proyecto para simular células vivas: cómo se alimentan, qué residuos generan, cómo se reproducen y con qué probabilidad mutan. Se parte de una **célula genérica** (cuya única función es "vivir") y se especializa después por tipos celulares.

## Cómo está organizado

| Ruta | Qué contiene |
|---|---|
| [journal.md](journal.md) | **Leer primero**: contexto, decisiones vigentes y siguiente paso |
| [plan.md](plan.md) | Plan completo en 5 fases (0–4), con modelos, validaciones y lecturas |
| [teoria/](teoria/) | Documentación teórica: `biologia/` (01–09), `modelizacion/` (00–04) |
| [scripts/](scripts/) | Utilidades (exportar la teoría a PDF, generar los diagramas) |

## Exportar la teoría a PDF

```
python scripts/exportarTeoria.py
```

Genera `export/teoria.pdf` (41 páginas A4: portada → página en blanco → índice → página en blanco, sin numeración; los capítulos empiezan en página nueva con la numeración arrancando en el capítulo 1 como página 1; 16 figuras numeradas). Requisitos: `pandoc` (vale `pip install pypandoc-binary`) y un motor LaTeX (`xelatex`, `lualatex`, `pdflatex` o `tectonic`); sin motor LaTeX el script genera HTML en su lugar. Otras opciones: `--html`, `--salida archivo.pdf`, `--titulos a.md b.md`, `--sin-indice`, `--titulo "…"`, `--ayuda`. La carpeta `export/` está en `.gitignore` por ser un artefacto generado.

## Diagramas de la teoría

Los 16 diagramas de `teoria/imagenes/` están versionados y son generados por script (no a mano):

```
python scripts/generar_diagramas.py           # todos → teoria/imagenes/
python scripts/generar_diagramas.py --solo 06 M00   # solo algunas claves (01–09, 04B, M0, M1, M01–M04)
```

Requiere `matplotlib`. Si se modifican los diagramas, regenerar y revisar; los markdown los referencian con rutas relativas (`../imagenes/…`).

## Estado

Fase 0 completada (especificación de la célula genérica en [teoria/biologia/09-celula-generic.md](teoria/biologia/09-celula-generic.md)). Siguiente paso: Fase 1, modelo EDO de una célula en Python (numpy/matplotlib + scipy) con las 3 validaciones del plan.

## Requisitos previstos

Python 3 con `numpy`, `matplotlib` y `scipy` (la visualización espacial llegará después con Pygame o Plotly).
