> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# AGENTS.md

Guidance for AI agents working in this repository.

## What this is

`cell-lab` is a **cell processes simulator**: software that simulates how cells feed,
what waste they generate, how they reproduce and with what probability they mutate.
It starts from a **generic cell** (whose only function is to "live") and later
specializes it into cell types. The project advances **from simple to complex, in
5 phases (0–4)**, validating each phase before adding details.

**Current state:** Phase 0 complete (theory and functional specification documented).
Next step: Phase 1 — single-cell ODE model in Python.

## Read first

1. [journal.md](journal.md) — context, current decisions (D1–D10), status and conversation history. **The source of truth for resuming work.**
2. [plan.md](plan.md) — the full 5-phase plan: models, parameter tables, readings, validation criteria.
3. [README.md](README.md) — organization and commands.

## Layout

| Path | Contents |
|---|---|
| `journal.md` | Project context and decisions. Update it after substantive changes. |
| `plan.md` | Phase plan (0–4) and cross-cutting technical decisions. |
| `teoria/` | **Spanish** theory (the original source): `biologia/` docs 01–09, `modelizacion/` docs 00–04, `imagenes/` (22 PNGs: 16 script diagrams + 6 AI illustrations). |
| `theory/` | **English** mirror of `teoria/`: `biology/`, `modeling/`, `images/`. Keep in sync. |
| `scripts/` | `generate_diagrams.py`, `export_theory.py`, `adjust_code.lua`. |
| `export/` | Generated PDF/HTML output. Gitignored: never edit or commit anything here. |

## Commands

```
python scripts/generate_diagrams.py                # all diagrams -> teoria/imagenes/ (Spanish, default)
python scripts/generate_diagrams.py --lang en      # all -> theory/images/
python scripts/generate_diagrams.py --only 06 M00  # subset by key (01–09, 04B, M0, M1, M01–M04)

python scripts/export_theory.py                    # 14 theory docs -> export/teoria.pdf
python scripts/export_theory.py --lang en          # -> export/theory.pdf
```

Requirements: `matplotlib` for diagrams; `pandoc` (e.g. `pip install pypandoc-binary`)
plus a LaTeX engine (`xelatex`/`lualatex`/`pdflatex`/`tectonic`) for the PDF export —
without an engine the script falls back to HTML. Planned simulation dependencies:
`numpy`, `matplotlib`, `scipy` (visualization later with Pygame or Plotly).

## Conventions

### Bilingual mirror

- `teoria/` (Spanish) is the original; `theory/` (English) mirrors it document by
  document. Apply every content change to **both**, keeping parallel filenames and
  image paths (`../imagenes/…` in `teoria/`, `../images/…` in `theory/`).
- Diagrams are drawn from Spanish string keys; `--lang en` translates them through
  `EN_TRANSLATIONS` in `generate_diagrams.py`. Register any new diagram string there
  (purely symbolic strings are registered as identity mappings).
- Root markdown (`README.md`, `journal.md`, `plan.md`) is written in English.

### AI authorship note

- Every `.md` file starts with `> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next`; every `.py`
  carries `# IA: …` on line 2; `.lua` files carry `-- IA: …` on line 1.
  `export_theory.py` collects these notes and prints them (deduplicated) only on the
  PDF cover.

### Diagrams

- The 16 PNGs are **script-generated and versioned on purpose** — never hand-edit
  them. Change `generate_diagrams.py` and regenerate; then review the result
  (label overlaps and spacing have been a recurring pain point in this repo's history).
- The 6 **AI-generated biological illustrations** (prokaryote/eukaryote, organelles,
  membrane transport, DNA helix, cytokinesis, cell types) are a separate category:
  generated with the `qwen-image-2.1-turbo` image model and hand-reviewed. The model
  garbles multi-word labels, so prompts stay label-only and anything misspelled is
  rejected and regenerated. Text-bearing ones exist in both trees (ES in
  `teoria/imagenes/`, EN in `theory/images/`); text-free ones are the same file in
  both folders. They are versioned but NOT script-generated: never regenerate them
  with `generate_diagrams.py`.
- Keys: `01`–`09` = biology docs, `04B` = glucose pathway, `M0`/`M1` = modeling
  introduction (modeling cycle, Monod kinetics), `M01`–`M04` = one per plan phase.
- In markdown, reference images with relative paths and **no width attribute** (they
  render correctly on GitHub/VS Code; the Lua filter adds `width=90%` for LaTeX only).

### Theory documents

- Titles carry a numeric prefix (`01 — …`); the PDF export strips it because pandoc
  numbers chapters automatically.
- Each document ends with a **"Para la simulación" / "For the simulation"** section
  connecting the theory to what must be implemented, and **sources are cited at the end**.
- Parameters must be tabulated with: biological meaning, default value, plausible
  range and **source** — separating *biological fact* from *design assumption*
  (requirement of `modelizacion/00`).
- Unified notation (audited — keep it): yields $Y_{E/S}$, $Y_{W/S}$; $K_s$ (Monod
  constant) vs $K_{car}$ (carrying capacity) — **never a bare $K$**; $\mu_{max}$ vs
  $V_{max}$ where applicable.

### Journal and docs discipline

- After substantive changes: update the decisions table in `journal.md` (D#;
  superseded decisions are **replaced**, not kept), the status/next-step checklist,
  and append a dated conversation-history entry.
- `README.md` tracks counts (14 docs, 22 figures); PDF page counts depend on the
  build machine and are recorded in the journal — update them after a rebuild

### Git

- Branch `master`; remote `github.com/marcpuigpinos/cell-lab`. The repository uses
  the **SHA-256 object format**, which the remote requires: never re-init or convert
  it to SHA-1 (a SHA-1 clone cannot push).
- Commit messages follow the existing style: short Spanish imperative summary,
  ASCII only (no accents), no trailing period — e.g. `Registra la decision D11: …`.
- Rename files with `git mv` to preserve history.
- `export/`, `out/`, `data/raw/` and virtualenvs are gitignored: generated artifacts
  do not belong in commits.

### PDF export quirks (`export_theory.py` + `adjust_code.lua`)

- pandoc runs with `--syntax-highlighting=none` (the `Highlighting` environment
  breaks with some LaTeX installs); `no_highlight_flag()` in `export_theory.py`
  probes `pandoc --help` because some builds (e.g. 3.7 on this machine) reject that
  flag and accept `--no-highlight` instead. The Lua filter emits the classic
  `verbatim` environment because `fancyvrb` is broken with the current LaTeX
  kernel.
- `pick_font()` substitutes the documented fonts when they are missing:
  Calibri → **Carlito** (metric-compatible, so the tuned pagination survives); the
  mono fallback must be a **static** family, because variable fonts (Noto Sans Mono)
  crash xdvipdfmx with `Invalid font: -1`. `babel_available()` drops the `lang`
  metadata on minimal TeX Live installs that lack babel-spanish.
- The script normalizes glyphs missing from the text fonts (`∈`, `✔`, `≤`, `≥`, `≈`,
  `×` → math mode) and strips accents inside `$…$` (Latin Modern Math lacks accented
  vowels). If documents start using other special glyphs, extend these maps.
- The layout is fixed and was tuned page by page: cover (no page number or footer) →
  blank → table of contents → blank → chapters, with pagination restarting at 1;
  page number in the footer **right only**; each document starts on a new page.
  `TEXT_WIDTH` in `adjust_code.lua` must match the geometry in `front_matter()`
  (A4, 22 mm margins = 470 pt).

## Roadmap

- **Phase 1 (next):** single-cell ODE — state $E$ (energy), $S$ (resource), $W$
  (waste); Monod kinetics $\mu(S)=\mu_{max}\,S/(K_s+S)$; energy balance, resource
  consumption and waste production; division as a point event at $E > E_{div}$; death
  at $E < E_{min}$ or $W > W_{toxic}$. Full system and parameter table in `plan.md`
  and `teoria/modelizacion/01`. **Validations that must pass without ad-hoc tweaks
  before advancing to Phase 2:** (1) unlimited resource → exponential growth up to
  the division threshold; (2) resource exhausted → energy decline and death;
  (3) very high waste → death from toxicity before starvation. Numerics:
  `scipy.integrate.solve_ivp`.
- Phases 2–4: N-cell population + chemostat (boom-bust) → true binary division with
  Gaussian mutation ($p_m$, $\sigma$) → 2D space with diffusion and cell types as
  parameter profiles (optionally via CompuCell3D / Cellular Potts). Phase-advance
  criteria are at the end of `plan.md`.
- Testing philosophy: validate the **model**, not just the code — tests per invariant
  (conservation of energy/matter, edge cases) plus comparison against analytical
  solutions (Monod, logistic).

## Working style

- The user has **no biology or medicine background**: every phase must include its
  theoretical basis with linked readings, and biology must be explained before it is
  used in a model.
- Prefer minimal models with explicit hierarchies of complexity
  (arXiv:2608.06998); do not jump to state-of-the-art machinery (e.g. HPC diffusion
  solvers, arXiv:2602.05017) before the simple phases are validated.