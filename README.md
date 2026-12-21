> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Cell processes simulator

Project to simulate living cells: how they feed, what waste they generate, how they reproduce and with what probability they mutate. It starts from a **generic cell** (whose only function is to "live") and later specializes by cell types.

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

Generates `export/teoria.pdf` (Spanish) or `export/theory.pdf` (English with `--lang en`) — 41 A4 pages each: cover → blank page → table of contents → blank page, unnumbered; chapters start on a new page with numbering starting at chapter 1 as page 1; 16 numbered figures. Requirements: `pandoc` (`pip install pypandoc-binary` works) and a LaTeX engine (`xelatex`, `lualatex`, `pdflatex` or `tectonic`); without a LaTeX engine the script generates HTML instead. Other options: `--html`, `--output file.pdf`, `--docs a.md b.md`, `--no-toc`, `--title "…"`, `--help`. The `export/` folder is in `.gitignore` because it is a generated artifact.

## Theory diagrams

The 16 diagrams in `teoria/imagenes/` (Spanish) and `theory/images/` (English) are versioned and script-generated (not hand-made):

```
python scripts/generate_diagrams.py                # all → teoria/imagenes/ (Spanish, default)
python scripts/generate_diagrams.py --lang en      # all → theory/images/ (English)
python scripts/generate_diagrams.py --only 06 M00  # only some keys (01–09, 04B, M0, M1, M01–M04)
```

Requires `matplotlib`. If the diagrams change, regenerate and review; the markdowns reference them with relative paths (`../imagenes/…` in `teoria/`, `../images/…` in `theory/`).

## Status

Phase 0 completed (generic cell specification in [teoria/biologia/09-celula-generic.md](teoria/biologia/09-celula-generic.md); English mirror in [theory/biology/09-generic-cell.md](theory/biology/09-generic-cell.md)). Next step: Phase 1, one-cell ODE model in Python (numpy/matplotlib + scipy) with the plan's 3 validations.

## Planned requirements

Python 3 with `numpy`, `matplotlib` and `scipy` (spatial visualization will come later with Pygame or Plotly).
