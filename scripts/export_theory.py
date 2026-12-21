#!/usr/bin/env python3
# IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next
"""Exports the project theory to a single PDF (or HTML).

Usage:
    python scripts/export_theory.py                 # all theory -> export/teoria.pdf
    python scripts/export_theory.py --lang en       # english theory -> export/theory.pdf
    python scripts/export_theory.py --html          # same, as HTML
    python scripts/export_theory.py --output other.pdf --docs plan.md journal.md
    python scripts/export_theory.py --help

Requirements: pandoc (or `pip install pypandoc-binary`) and a LaTeX engine
(xelatex / lualatex / pdflatex / tectonic). Without a LaTeX engine it outputs HTML.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Default reading order (the file number already gives the internal order)
DEFAULT_ORDER = [
    "teoria/biologia/01-que-es-una-celula.md",
    "teoria/biologia/02-organulos-y-estructura.md",
    "teoria/biologia/03-membrana-y-transporte.md",
    "teoria/biologia/04-metabolismo-y-energia.md",
    "teoria/biologia/05-adn-genes-y-proteinas.md",
    "teoria/biologia/06-ciclo-celular-y-reproduccion.md",
    "teoria/biologia/07-homeostasis-y-muerte-celular.md",
    "teoria/biologia/08-mutacion-y-variacion.md",
    "teoria/biologia/09-celula-generic.md",
    "teoria/modelizacion/00-introduccion-modelizacion.md",
    "teoria/modelizacion/01-modelo-EDO-una-celula.md",
    "teoria/modelizacion/02-poblacion-y-entorno.md",
    "teoria/modelizacion/03-reproduccion-y-mutacion.md",
    "teoria/modelizacion/04-espacio-tejidos-especializacion.md",
]

# Default reading order in English (theory/ mirror)
DEFAULT_ORDER_EN = [
    "theory/biology/01-what-is-a-cell.md",
    "theory/biology/02-organelles-and-structure.md",
    "theory/biology/03-membrane-and-transport.md",
    "theory/biology/04-metabolism-and-energy.md",
    "theory/biology/05-dna-genes-and-proteins.md",
    "theory/biology/06-cell-cycle-and-reproduction.md",
    "theory/biology/07-homeostasis-and-cell-death.md",
    "theory/biology/08-mutation-and-variation.md",
    "theory/biology/09-generic-cell.md",
    "theory/modeling/00-introduction-to-modeling.md",
    "theory/modeling/01-ode-model-of-a-cell.md",
    "theory/modeling/02-population-and-environment.md",
    "theory/modeling/03-reproduction-and-mutation.md",
    "theory/modeling/04-space-tissues-specialization.md",
]

TITLE = ""
SUBTITLE = ""
AI_MODELS: list[str] = []   # collected from the "> IA: ..." notes of the documents

RE_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]*\.md)(#[^)]*)?\)")
RE_IMG = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)(\))")
RE_H1 = re.compile(r"^#\s+(.*)$", re.M)
# "NN — " prefix the documents are named with; pandoc numbers the chapters
# automatically (1., 1.1., ...), so the PDF drops it
RE_NUM_PREFIX = re.compile(r"^\d{1,2}\s*[—–-]\s*")
RE_AI_NOTE = re.compile(
    r"^[ \t]*>[ \t]*IA[ \t]*:[ \t]*(?P<models>[^\r\n]+)[ \t]*\r?\n(?:\r?\n)?",
    re.M | re.I,
)

# Symbols the text fonts (Calibri/Consolas) do not contain: written in math mode
MATH_FALLBACK = {
    "∈": r"$\in$",
    "✔": r"$\checkmark$",
    "≤": r"$\leq$",
    "≥": r"$\geq$",
    "≈": r"$\approx$",
    "×": r"$\times$",
}
RE_MATH = re.compile(r"\$\$.*?\$\$|\\\(.+?\\\)|\$[^$\n]+\$", re.S)
ACCENTS = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN")


def slug(index: int) -> str:
    return f"sec{index:02d}"


def resolve_path(rel: str, origin: Path) -> Path:
    return (origin.parent / rel).resolve()


def normalize_symbols(text: str) -> str:
    """Normalizes problematic glyphs outside code blocks.

    - Inside $...$ the diacritics are removed: math fonts (Latin Modern
      Math) do not include accented vowels and LaTeX drops that glyph.
    - Outside math, symbols without a glyph in the text font are
      rewritten in LaTeX.
    """
    lines: list[str] = []
    in_code = False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            lines.append(line)
            continue
        if in_code:
            lines.append(line)
            continue

        parts: list[tuple[str, str]] = []
        pos = 0
        for m in RE_MATH.finditer(line):
            parts.append(("txt", line[pos:m.start()]))
            parts.append(("mat", m.group(0)))
            pos = m.end()
        parts.append(("txt", line[pos:]))

        new_line: list[str] = []
        for kind, chunk in parts:
            if not chunk:
                continue
            if kind == "mat":
                new_line.append(chunk.translate(ACCENTS))
            else:
                for ch, latex in MATH_FALLBACK.items():
                    chunk = chunk.replace(ch, latex)
                new_line.append(chunk)
        lines.append("".join(new_line))
    return "\n".join(lines)


def process_links(text: str, origin: Path, destinations: dict[Path, str]) -> str:
    """Links internal references and drops pages already included."""

    def repl(m: re.Match) -> str:
        label, path = m.group(1), m.group(2)
        abs_path = resolve_path(path, origin)
        if abs_path in destinations:
            return f"[{label}](#{destinations[abs_path]})"
        # Document outside the PDF: kept as text, not as a broken link
        return f"{label} *(see {Path(path).name})*"

    return RE_LINK.sub(repl, text)


def rewrite_images(text: str, origin: Path) -> str:
    """Rewrites image paths to be relative to the repo root.

    In standalone md files images are referenced as ../imagenes/x.png (relative to
    the document, so GitHub/VS Code can show them). The combined markdown lives in
    export/ but pandoc runs with cwd=ROOT; rewriting the paths avoids broken
    links in the PDF.
    """

    def repl(m: re.Match) -> str:
        try:
            rel = resolve_path(m.group(2), origin).relative_to(ROOT).as_posix()
        except ValueError:
            return m.group(0)  # Image outside the repo: leave as is
        return f"{m.group(1)}{rel}{m.group(3)}"

    return RE_IMG.sub(repl, text)


def collect_ai_models(text: str) -> str:
    """Extracts the "> IA: model1, model2" note and removes it from the text.

    The note lives in the .md files to record authorship; in the PDF it makes
    no sense to repeat it before every chapter, so all models are collected and
    printed once, on the cover.
    """

    def repl(m: re.Match) -> str:
        for model in m.group("models").split(","):
            model = model.strip()
            if model and model not in AI_MODELS:
                AI_MODELS.append(model)
        return ""

    return RE_AI_NOTE.sub(repl, text)


def no_highlight_flag(pandoc: str) -> list[str]:
    """Disable code highlighting with whichever flag the pandoc binary knows.

    --syntax-highlighting=none is the documented flag (pandoc >= 3.9 in the
    journal's history), but some pandoc builds reject it as unknown option;
    those accept --no-highlight instead. If neither exists, fall back to
    pandoc's default (the pseudo-code block uses the `text` language, which
    is not highlighted anyway).
    """
    try:
        help_text = subprocess.run(
            [pandoc, "--help"], capture_output=True, text=True, encoding="utf-8"
        ).stdout
    except OSError:
        return []
    if "--syntax-highlighting" in help_text:
        return ["--syntax-highlighting=none"]
    if "--no-highlight" in help_text:
        return ["--no-highlight"]
    return []


def pick_font(requested: str, fallbacks: list[str]) -> str:
    """Return a font family that actually exists on this machine.

    The documented PDF layout uses Calibri/Consolas (the MiKTeX machine in the
    journal history). Where they are not installed, fall back to substitutes:
    Carlito is metric-compatible with Calibri, so the page-by-page tuned
    pagination survives the swap. If fontconfig is unavailable (e.g. Windows),
    keep the documented fonts and let fontspec report as before.
    """
    try:
        out = subprocess.run(
            ["fc-list", ":", "family"], capture_output=True, text=True, encoding="utf-8"
        ).stdout
    except (OSError, ValueError):
        return requested
    families = {f.strip() for line in out.splitlines() for f in line.split(",")}
    for cand in [requested, *fallbacks]:
        if cand in families:
            return cand
    return requested


MAIN_FONT = pick_font("Calibri", ["Carlito", "Liberation Sans"])
# Static families only: variable fonts (e.g. Noto Sans Mono) make xdvipdfmx
# die with "Invalid font: -1" under XeTeX on some installs.
MONO_FONT = pick_font("Consolas", ["Liberation Mono", "Adwaita Mono", "Latin Modern Mono", "Noto Sans Mono"])

BABEL_LANG_FILES = {"es": "spanish", "en": "english"}


def babel_available(lang: str) -> bool:
    """True when babel has the language dictionary installed.

    Minimal TeX Live installs ship babel-english but not babel-spanish, and
    pandoc's \\usepackage[..]{babel} then fails the whole build. When the
    dictionary is missing the `lang` metadata is simply omitted: the text
    still typesets (XeLaTeX handles UTF-8 natively), only hyphenation and
    language shorthands fall back to the defaults.
    """
    name = BABEL_LANG_FILES.get(lang)
    if not name:
        return False
    try:
        out = subprocess.run(
            ["kpsewhich", f"{name}.ldf"], capture_output=True, text=True, encoding="utf-8"
        )
    except (OSError, ValueError):
        return True  # no kpsewhich available: keep the documented behaviour
    return bool(out.stdout.strip())


def find_pandoc() -> str | None:
    exe = shutil.which("pandoc")
    if exe:
        return exe
    try:  # pypandoc-binary ships its own executable
        import pypandoc

        return pypandoc.get_pandoc_path()
    except Exception:
        return None


def find_engine() -> str | None:
    for engine in ("xelatex", "lualatex", "pdflatex", "tectonic"):
        exe = shutil.which(engine)
        if exe:
            return exe
    # MiKTeX puts its binaries in a fixed path, not always on PATH
    base = Path.home() / "AppData" / "Local" / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64"
    for engine in ("xelatex", "lualatex", "pdflatex", "tectonic"):
        candidate = base / f"{engine}.exe"
        if candidate.is_file():
            return str(candidate)
    return None


def front_matter(title: str, subtitle: str, html: bool = False, lang: str = "es") -> str:
    en = lang == "en"
    today = dt.date.today().strftime("%Y-%m-%d" if en else "%d/%m/%Y")
    author = ("Project: cell processes simulator" if en
              else "Proyecto simulador de procesos celulares")
    footer = ("Theory — cell processes simulator" if en
              else "Teoría — simulador de procesos celulares")
    lines = [
        "---",
        f'title: "{title}"',
        f'subtitle: "{subtitle}"',
        f'author: "{author}"',
        (f'date: "Generated on {today}"' if en else f'date: "Generado el {today}"'),
        *([f"lang: {lang}"] if babel_available(lang) else []),
        ("toc-title: Table of contents" if en else "toc-title: Índice"),
        "toc-depth: 1",
        "fontsize: 11pt",
        "geometry: a4paper, top=2.3cm, bottom=2.3cm, left=2.2cm, right=2.2cm",
        f"mainfont: {MAIN_FONT}",
        f"monofont: {MONO_FONT}",
        "colorlinks: true",
        "linkcolor: blue",
        "urlcolor: blue",
        "link-captions: false",
        # Note: there cannot be two header-includes keys; the last one would win
        "header-includes:",
        "  - \\usepackage[dvipsnames]{xcolor}",
        "  - \\usepackage{longtable,booktabs,array}",
        "  - \\usepackage{fancyhdr}",
        "  - \\pagestyle{fancy}",
        "  - \\fancyfoot[R]{\\footnotesize\\thepage}",
        # The pandoc template puts the page number in the center of the footer
        # (~\\fancyfoot[C]){\\thepage}; we empty it so it does not appear twice
        "  - \\fancyfoot[C]{}",
        f"  - \\fancyfoot[L]{{\\footnotesize {footer}}}",
        "  - \\renewcommand{\\headrulewidth}{0pt}",
        # Long pieces (inline code) that do not fit: better a loose line than
        # overflowing the margin
        "  - \\sloppy",
    ]
    if not html:
        # Page order: cover -> blank -> TOC -> blank -> chapter 1.
        # Pandoc emits include-before right after the title block and before
        # the TOC. It all goes in a raw LaTeX block so pandoc does not
        # reinterpret it. The first pages carry no number nor footer; the first
        # chapter (assembled in build) restarts pagination at 1.
        body = "\\thispagestyle{empty}\n"
        if AI_MODELS:
            models = ", ".join(AI_MODELS)
            body += "{\\centering\\smallskip\\small IA: " + models + "\\par}\n"
        body += "\\newpage\n"
        body += "\\pagestyle{empty}\n"   # blank page and TOC without number nor footer
        body += "\\null\n"               # the blank page really exists
        body += "\\newpage\n"
        lines += [
            "include-before:",
            "  - |",
            "    ```{=latex}",
        ]
        lines += ["    " + l for l in body.split("\n")]
        lines += ["    ```"]
    lines += ["---", ""]
    return "\n".join(lines)


def build(files: list[Path], html: bool = False, lang: str = "es") -> str:
    destinations = {f: slug(i + 1) for i, f in enumerate(files)}
    parts: list[str] = []

    for i, file in enumerate(files):
        text = file.read_text(encoding="utf-8")

        # The AI authorship note is collected for the cover, not repeated per chapter
        text = collect_ai_models(text)

        # The document header gets an identifier so links can point at it
        headers = list(RE_H1.finditer(text))
        if headers:
            c = headers[0]
            title = RE_NUM_PREFIX.sub("", c.group(1).strip())
            text = text[: c.start()] + f"# {title} {{#{slug(i + 1)}}}" + text[c.end():]

        text = process_links(text, file, destinations)
        text = rewrite_images(text, file)
        text = normalize_symbols(text)

        if i == 0:
            # TOC (last page without number) -> blank page -> chapter 1
            # starts with normal pagination (footer and number) at page 1
            block = (
                "\\newpage\n"            # closes the TOC page
                "\\null\n"               # blank page
                "\\newpage\n"            # closes the blank page
                "\\setcounter{page}{1}\n"
                "\\pagestyle{fancy}\n"
                "\\thispagestyle{fancy}\n"
            )
            parts.append("\n\n```{=latex}\n" + block + "```\n\n" + text.strip())
        else:
            # Each document (H1) starts on a new page
            parts.append("\n\n\\newpage\n\n" + text.strip())

    return front_matter(TITLE, SUBTITLE, html, lang) + "\n".join(parts) + "\n"


def main() -> int:
    global TITLE, SUBTITLE
    AI_MODELS.clear()

    p = argparse.ArgumentParser(add_help=False, description="Exports the theory to PDF/HTML.")
    p.add_argument("-h", "--help", action="store_true")
    p.add_argument("--lang", choices=["es", "en"], default="es",
                   help="Language of the documentation to export (es -> teoria/, en -> theory/)")
    p.add_argument("--output", "-o", default=None, help="Output file path")
    p.add_argument("--docs", nargs="*", default=None, metavar="MD",
                   help="Markdown to export (default: the 14 theory docs)")
    p.add_argument("--html", action="store_true", help="Output self-contained HTML")
    p.add_argument("--engine", default=None, help="LaTeX engine (xelatex by default)")
    p.add_argument("--no-toc", action="store_true", help="Without table of contents")
    p.add_argument("--keep-md", action="store_true",
                   help="Do not delete the temporary combined markdown (for debugging)")
    p.add_argument("--title", default=None,
                   help="PDF title (default: per language)")
    p.add_argument("--subtitle", default=None,
                   help="PDF subtitle (default: per language)")
    a = p.parse_args()

    if a.help:
        print(__doc__)
        return 0

    en = a.lang == "en"
    TITLE = a.title if a.title else (
        "Theory — From the living cell to the mathematical model" if en
        else "Teoría — De la célula viva al modelo matemático")
    SUBTITLE = a.subtitle if a.subtitle else (
        "Cell processes simulator · Phase 0 documentation" if en
        else "Simulador de procesos celulares · documentación de la Fase 0")

    relative = a.docs if a.docs else (
        DEFAULT_ORDER_EN if en else DEFAULT_ORDER)
    files: list[Path] = []
    for r in relative:
        f = (ROOT / r).resolve()
        if not f.is_file():
            print(f"[error] does not exist: {f}", file=sys.stderr)
            return 2
        files.append(f)

    pandoc = find_pandoc()
    if not pandoc:
        print("[error] pandoc missing. Install pandoc or run: pip install pypandoc-binary", file=sys.stderr)
        return 3

    html = a.html
    engine = None if html else (a.engine or find_engine())
    if not html and not engine:
        print("[warning] no LaTeX engine found; generating HTML instead.")
        html = True

    if a.output:
        output = Path(a.output).resolve()
    else:
        name = ("theory" if en else "teoria") + (".html" if html else ".pdf")
        output = ROOT / "export" / name
    output.parent.mkdir(parents=True, exist_ok=True)

    # pandoc runs from the root so it can resolve relative paths
    merged = build(files, html=html, lang=a.lang)
    temp = output.parent / f".{output.stem}.merged.md"
    temp.write_text(merged, encoding="utf-8")

    cmd = [
        pandoc,
        str(temp),
        "-f", "markdown+tex_math_dollars+header_attributes",
        "-t", "html5" if html else "latex",
        "-o", str(output),
        "--standalone",
        "--wrap=none",
    ]
    if not html:
        # The code blocks are ASCII diagrams: without highlighting we avoid the
        # Highlighting environment, which fails with some LaTeX versions.
        # The flag name differs between pandoc versions (--syntax-highlighting
        # is unknown on some installs), so probe which one the binary knows.
        cmd += no_highlight_flag(pandoc)
        lua_filter = ROOT / "scripts" / "adjust_code.lua"
        if lua_filter.is_file():
            # Adjusts each block's font size so it does not overflow
            cmd += ["--lua-filter", str(lua_filter)]
    if not a.no_toc:
        cmd += ["--toc", "--toc-depth=1"]
    if html:
        cmd += ["--embed-resources", "--self-contained"]
    else:
        cmd += [f"--pdf-engine={engine}", "--number-sections"]

    print(f"[pandoc] {Path(pandoc).name}  [engine] {engine or 'html'}")
    print(f"[doc]    {len(files)} documents → {output}")
    print(f"[ai]     models collected: {', '.join(AI_MODELS) or '(none)'}")
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    if not a.keep_md:
        temp.unlink(missing_ok=True)

    errors: list[str] = []
    missing: set[str] = set()
    following = False          # continuation of a multiline MiKTeX warning
    for l in (r.stderr or "").splitlines():
        if not l.strip():
            continue
        if "Missing character" in l:
            missing.add(l.split("no ", 1)[1].split(" in font", 1)[0])
            following = False
        elif "requested release" in l or "but only release" in l:
            # MiKTeX warns that its LaTeX is older than the one pandoc asks for
            following = True
        elif following and not l.startswith("["):
            continue
        else:
            following = False
            errors.append(l)
    if missing:
        print("[warning] glyphs without font: " + " ".join(sorted(missing)), file=sys.stderr)
    if errors:
        print("\n".join(errors[-8:]), file=sys.stderr)
    if r.returncode != 0 or not output.exists():
        print("[error] pandoc failed", file=sys.stderr)
        return 4

    print(f"[ok] {output}  ({output.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())