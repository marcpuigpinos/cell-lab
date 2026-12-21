> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Cell processes simulator

Project to simulate living cells: how they feed, what waste they generate, how they reproduce and with what probability they mutate. It starts from a **generic cell** (whose only function is to "live") and later specializes by cell types.

The objective is **educational**: to understand, from scratch and step by step, how living cells work and how to translate that biology into a mathematical model and a working simulation. The theory documentation ([teoria/](teoria/) in Spanish, [theory/](theory/) in English) is part of the learning material, not just a reference.

## How it is organized

| Path | What it contains |
|---|---|
| [journal.md](journal.md) | **Read first**: context, current decisions and next step |
| [plan.md](plan.md) | Full 5-phase plan (0–4), with models, validations and readings |
| [teoria/](teoria/) | Theoretical documentation in Spanish: `biologia/` (01–09), `modelizacion/` (00–04) |
| [theory/](theory/) | English mirror of `teoria/`: `biology/` (01–09), `modeling/` (00–04) |
| [scripts/](scripts/) | Utilities (export the theory to PDF, generate the diagrams) |

## Exporting the theory to PDF

```
python scripts/export_theory.py             # Spanish theory -> export/teoria.pdf
python scripts/export_theory.py --lang en   # English theory -> export/theory.pdf
```

Generates `export/teoria.pdf` (Spanish) or `export/theory.pdf` (English with `--lang en`) — 47 A4 pages each: cover → blank page → table of contents → blank page, unnumbered; chapters start on a new page with numbering starting at chapter 1 as page 1; 22 numbered figures. Requirements: `pandoc` (`pip install pypandoc-binary` works) and a LaTeX engine (`xelatex`, `lualatex`, `pdflatex` or `tectonic`); without a LaTeX engine the script generates HTML instead. Other options: `--html`, `--output file.pdf`, `--docs a.md b.md`, `--no-toc`, `--title "…"`, `--help`. The `export/` folder is in `.gitignore` because it is a generated artifact.

## Theory diagrams

The 22 figures in `teoria/imagenes/` (Spanish) and `theory/images/` (English) come from two sources:

- **16 script-generated diagrams** (flowcharts, curves, state machines), versioned and regenerated with:

  ```
  python scripts/generate_diagrams.py                # all → teoria/imagenes/ (Spanish, default)
  python scripts/generate_diagrams.py --lang en      # all → theory/images/ (English)
  python scripts/generate_diagrams.py --only 06 M00  # only some keys (01–09, 04B, M0, M1, M01–M04)
  ```

  Requires `matplotlib`. If the diagrams change, regenerate and review.

- **6 AI-generated biological illustrations** (prokaryote vs eukaryote, organelle map, membrane transport, DNA helix, cytokinesis, cell types), generated with the `qwen-image-2.1-turbo` image model and hand-reviewed for label spelling. The ones carrying text exist in both languages (`teoria/imagenes/` in Spanish, `theory/images/` in English); the text-free ones (DNA helix, cytokinesis) are the same file in both folders. They are versioned on purpose but are **not** script-generated: never regenerate them with `generate_diagrams.py`; a rejected one is only replaced by generating a new, reviewed version.

The markdowns reference everything with relative paths (`../imagenes/…` in `teoria/`, `../images/…` in `theory/`).

## Status

Phase 0 completed (generic cell specification in [teoria/biologia/09-celula-generic.md](teoria/biologia/09-celula-generic.md); English mirror in [theory/biology/09-generic-cell.md](theory/biology/09-generic-cell.md)). Next step: Phase 1, one-cell ODE model in Python (numpy/matplotlib + scipy) with the plan's 3 validations.

## Planned requirements

Python 3 with `numpy`, `matplotlib` and `scipy` (spatial visualization will come later with Pygame or Plotly).
