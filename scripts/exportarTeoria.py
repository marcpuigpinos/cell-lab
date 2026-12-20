#!/usr/bin/env python3
"""Exporta la teoria del proyecto a un unico PDF (o HTML).

Uso:
    python scripts/exportarTeoria.py                 # toda la teoria -> export/teoria.pdf
    python scripts/exportarTeoria.py --html          # lo mismo, en HTML
    python scripts/exportarTeoria.py --salida otro.pdf --titulos plan.md journal.md
    python scripts/exportarTeoria.py --ayuda

Requisitos: pandoc (o `pip install pypandoc-binary`) y un motor LaTeX
(xelatex / lualatex / pdflatex / tectonic). Sin motor LaTeX genera HTML.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Orden de lectura por defecto (el numero del fichero ya indica el orden interno)
ORDEN_POR_DEFECTO = [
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

TITULO = ""
SUBTITULO = ""
MODELOS_IA: list[str] = []   # recopilados de las notas "> IA: ..." de los documentos

RE_LI = re.compile(r"\[([^\]]+)\]\(([^)\s]*\.md)(#[^)]*)?\)")
RE_IMG = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)(\))")
RE_H1 = re.compile(r"^#\s+(.*)$", re.M)
# Prefijo "NN — " con el que se nombran los documentos; pandoc ya numera los
# capitulos automaticamente (1., 1.1., ...), asi que en el PDF se omite
RE_PREFIJO_H1 = re.compile(r"^\d{1,2}\s*[—–-]\s*")
RE_NOTA_IA = re.compile(
    r"^[ \t]*>[ \t]*IA[ \t]*:[ \t]*(?P<modelos>[^\r\n]+)[ \t]*\r?\n(?:\r?\n)?",
    re.M | re.I,
)

# Simbolos que las fuentes de texto (Calibri/Consolas) no contienen: se escriben en modo matematico
MATH_FALLBACK = {
    "∈": r"$\in$",
    "✔": r"$\checkmark$",
    "≤": r"$\leq$",
    "≥": r"$\geq$",
    "≈": r"$\approx$",
    "×": r"$\times$",
}
RE_MATH = re.compile(r"\$\$.*?\$\$|\\\(.+?\\\)|\$[^$\n]+\$", re.S)
DIACRITICOS = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN")


def slug(indice: int) -> str:
    return f"sec{indice:02d}"


def resuelve_ruta(rel: str, origen: Path) -> Path:
    return (origen.parent / rel).resolve()


def normaliza_simbolos(texto: str) -> str:
    """Normaliza glifos problematicos fuera de los bloques de codigo.

    - Dentro de $...$ se quitan los diacríticos: las fuentes matemáticas (Latin Modern
      Math) no incluyen vocales acentuadas y LaTeX pierde ese glifo.
    - Fuera de las matemáticas, los símbolos sin glifo en la fuente de texto se
      reescriben en LaTeX.
    """
    lineas: list[str] = []
    en_codigo = False
    for linea in texto.split("\n"):
        if linea.lstrip().startswith("```"):
            en_codigo = not en_codigo
            lineas.append(linea)
            continue
        if en_codigo:
            lineas.append(linea)
            continue

        partes: list[tuple[str, str]] = []
        pos = 0
        for m in RE_MATH.finditer(linea):
            partes.append(("txt", linea[pos:m.start()]))
            partes.append(("mat", m.group(0)))
            pos = m.end()
        partes.append(("txt", linea[pos:]))

        nueva: list[str] = []
        for tipo, trozo in partes:
            if not trozo:
                continue
            if tipo == "mat":
                nueva.append(trozo.translate(DIACRITICOS))
            else:
                for ch, latex in MATH_FALLBACK.items():
                    trozo = trozo.replace(ch, latex)
                nueva.append(trozo)
        lineas.append("".join(nueva))
    return "\n".join(lineas)


def procesar(texto: str, origen: Path, destinos: dict[Path, str]) -> str:
    """Enlaza los enlaces internos y elimina las paginas ya incluidas."""

    def repl(m: re.Match) -> str:
        etiqueta, ruta = m.group(1), m.group(2)
        abs_ruta = resuelve_ruta(ruta, origen)
        if abs_ruta in destinos:
            return f"[{etiqueta}](#{destinos[abs_ruta]})"
        # Documento fuera del PDF: se queda como texto, no como enlace roto
        return f"{etiqueta} *(ver {Path(ruta).name})*"

    return RE_LI.sub(repl, texto)


def reescribe_imagenes(texto: str, origen: Path) -> str:
    """Reescribe las rutas de imagenes a relativas de la raiz del repo.

    En los md sueltos las imagenes se refieren como ../imagenes/x.png (relativo al
    documento, para que GitHub/VS Code las muestren). El markdown combinado vive en
    export/ pero pandoc se ejecuta con cwd=RAIZ; reescribir las rutas evita enlaces
    rotos en el PDF.
    """

    def repl(m: re.Match) -> str:
        try:
            rel = resuelve_ruta(m.group(2), origen).relative_to(RAIZ).as_posix()
        except ValueError:
            return m.group(0)  # Imagen fuera del repo: se deja como esta
        return f"{m.group(1)}{rel}{m.group(3)}"

    return RE_IMG.sub(repl, texto)


def recopila_modelos(texto: str) -> str:
    """Extrae la nota "> IA: modelo1, modelo2" y la quita del texto.

    La nota vive en los .md para dejar constancia de la autoria; en el PDF no
    tiene sentido repetirla ante cada capitulo, asi que se recopilan todos los
    modelos y se imprimen una sola vez, en la portada.
    """

    def repl(m: re.Match) -> str:
        for modelo in m.group("modelos").split(","):
            modelo = modelo.strip()
            if modelo and modelo not in MODELOS_IA:
                MODELOS_IA.append(modelo)
        return ""

    return RE_NOTA_IA.sub(repl, texto)


def encuentra_pandoc() -> str | None:
    exe = shutil.which("pandoc")
    if exe:
        return exe
    try:  # pypandoc-binary trae su propio ejecutable
        import pypandoc

        return pypandoc.get_pandoc_path()
    except Exception:
        return None


def encuentra_motor() -> str | None:
    for motor in ("xelatex", "lualatex", "pdflatex", "tectonic"):
        exe = shutil.which(motor)
        if exe:
            return exe
    # MiKTeX deja sus binarios en una ruta fija, no siempre en el PATH
    base = Path.home() / "AppData" / "Local" / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64"
    for motor in ("xelatex", "lualatex", "pdflatex", "tectonic"):
        candidato = base / f"{motor}.exe"
        if candidato.is_file():
            return str(candidato)
    return None


def front_matter(titulo: str, subtitulo: str, html: bool = False) -> str:
    hoy = dt.date.today().strftime("%d/%m/%Y")
    lineas = [
        "---",
        f'title: "{titulo}"',
        f'subtitle: "{subtitulo}"',
        f'author: "Proyecto simulador de procesos celulares"',
        f'date: "Generado el {hoy}"',
        "lang: es",
        "toc-title: Índice",
        "toc-depth: 1",
        "fontsize: 11pt",
        "geometry: a4paper, top=2.3cm, bottom=2.3cm, left=2.2cm, right=2.2cm",
        "mainfont: Calibri",
        "monofont: Consolas",
        "colorlinks: true",
        "linkcolor: blue",
        "urlcolor: blue",
        "link-captions: false",
        # Nota: no puede haber dos claves header-includes; la ultima ganaria
        "header-includes:",
        "  - \\usepackage[dvipsnames]{xcolor}",
        "  - \\usepackage{longtable,booktabs,array}",
        "  - \\usepackage{fancyhdr}",
        "  - \\pagestyle{fancy}",
        "  - \\fancyfoot[R]{\\footnotesize\\thepage}",
        # La plantilla de pandoc pone el numero de pagina en el centro del pie
        # (~\\fancyfoot[C]){\\thepage}; lo vaciamos para que no salga duplicado
        "  - \\fancyfoot[C]{}",
        "  - \\fancyfoot[L]{\\footnotesize Teoría — simulador de procesos celulares}",
        "  - \\renewcommand{\\headrulewidth}{0pt}",
        # Trozos largos (codigo inline) que no caben: mejor linea suelta que invadir el margen
        "  - \\sloppy",
    ]
    if not html:
        # Orden de paginas: portada -> blanco -> indice -> blanco -> capitulo 1.
        # Pandoc emite include-before justo despues del bloque de titulo y antes
        # del indice. Todo va en un bloque latex crudo para que pandoc no lo
        # reinterprete. Las primeras paginas van sin numero ni pie; el primer
        # capitulo (montado en construir) reactiva la paginacion desde la 1.
        cuerpo = "\\thispagestyle{empty}\n"
        if MODELOS_IA:
            modelos = ", ".join(MODELOS_IA)
            cuerpo += "{\\centering\\smallskip\\small IA: " + modelos + "\\par}\n"
        cuerpo += "\\newpage\n"
        cuerpo += "\\pagestyle{empty}\n"   # blanco e indice sin numero ni pie
        cuerpo += "\\null\n"               # la pagina en blanco existe de verdad
        cuerpo += "\\newpage\n"
        lineas += [
            "include-before:",
            "  - |",
            "    ```{=latex}",
        ]
        lineas += ["    " + l for l in cuerpo.split("\n")]
        lineas += ["    ```"]
    lineas += ["---", ""]
    return "\n".join(lineas)


def construir(ficheros: list[Path], html: bool = False) -> str:
    destinos = {f: slug(i + 1) for i, f in enumerate(ficheros)}
    partes: list[str] = []

    for i, fichero in enumerate(ficheros):
        texto = fichero.read_text(encoding="utf-8")

        # La nota de autoría IA se recopila para la portada y no se repite por capitulo
        texto = recopila_modelos(texto)

        # La cabecera del documento recibe un identificador para recibir los enlaces
        cabeceras = list(RE_H1.finditer(texto))
        if cabeceras:
            c = cabeceras[0]
            titulo = RE_PREFIJO_H1.sub("", c.group(1).strip())
            texto = texto[: c.start()] + f"# {titulo} {{#{slug(i + 1)}}}" + texto[c.end():]

        texto = procesar(texto, fichero, destinos)
        texto = reescribe_imagenes(texto, fichero)
        texto = normaliza_simbolos(texto)

        if i == 0:
            # Indice (ultima pagina sin numero) -> pagina en blanco -> el capitulo 1
            # arranca con paginacion normal (pie y numero) empezando por la pagina 1
            bloque = (
                "\\newpage\n"            # cierra la pagina del indice
                "\\null\n"               # pagina en blanco
                "\\newpage\n"            # cierra la pagina en blanco
                "\\setcounter{page}{1}\n"
                "\\pagestyle{fancy}\n"
                "\\thispagestyle{fancy}\n"
            )
            partes.append("\n\n```{=latex}\n" + bloque + "```\n\n" + texto.strip())
        else:
            # Cada documento (H1) empieza en pagina nueva
            partes.append("\n\n\\newpage\n\n" + texto.strip())

    return front_matter(TITULO, SUBTITULO, html) + "\n".join(partes) + "\n"


def main() -> int:
    global TITULO, SUBTITULO
    MODELOS_IA.clear()

    p = argparse.ArgumentParser(add_help=False, description="Exporta la teoría a PDF/HTML.")
    p.add_argument("-h", "--ayuda", action="store_true")
    p.add_argument("--salida", "-o", default=None, help="Ruta del fichero de salida")
    p.add_argument("--titulos", nargs="*", default=None, metavar="MD",
                   help="Markdown a exportar (por defecto: los 10 docs de teoria/)")
    p.add_argument("--html", action="store_true", help="Salir en HTML autocontenido")
    p.add_argument("--motor", default=None, help="Motor LaTeX (xelatex por defecto)")
    p.add_argument("--sin-indice", action="store_true", help="Sin tabla de contenido")
    p.add_argument("--conservar-md", action="store_true",
                   help="No borrar el markdown combinado provisional (para depurar)")
    p.add_argument("--titulo", default="Teoría — De la célula viva al modelo matemático")
    p.add_argument("--subtitulo", default="Simulador de procesos celulares · documentación de la Fase 0")
    a = p.parse_args()

    if a.ayuda:
        print(__doc__)
        return 0

    TITULO, SUBTITULO = a.titulo, a.subtitulo

    relativos = a.titulos if a.titulos else ORDEN_POR_DEFECTO
    ficheros: list[Path] = []
    for r in relativos:
        f = (RAIZ / r).resolve()
        if not f.is_file():
            print(f"[error] no existe: {f}", file=sys.stderr)
            return 2
        ficheros.append(f)

    pandoc = encuentra_pandoc()
    if not pandoc:
        print("[error] falta pandoc. Instala pandoc o ejecuta: pip install pypandoc-binary", file=sys.stderr)
        return 3

    html = a.html
    motor = None if html else (a.motor or encuentra_motor())
    if not html and not motor:
        print("[aviso] no encuentro motor LaTeX; genero HTML en su lugar.")
        html = True

    if a.salida:
        salida = Path(a.salida).resolve()
    else:
        salida = RAIZ / "export" / ("teoria.html" if html else "teoria.pdf")
    salida.parent.mkdir(parents=True, exist_ok=True)

    # pandoc se ejecuta desde la raiz para que resuelva las rutas relativas
    merged = construir(ficheros, html=html)
    temp = salida.parent / f".{salida.stem}.merged.md"
    temp.write_text(merged, encoding="utf-8")

    cmd = [
        pandoc,
        str(temp),
        "-f", "markdown+tex_math_dollars+header_attributes",
        "-t", "html5" if html else "latex",
        "-o", str(salida),
        "--standalone",
        "--wrap=none",
    ]
    if not html:
        # Los bloques de código son diagramas ASCII: sin resaltado evitamos el
        # entorno Highlighting, que falla con algunas versiones de LaTeX
        cmd += ["--syntax-highlighting=none"]
        filtro = RAIZ / "scripts" / "ajustaCodigo.lua"
        if filtro.is_file():
            # Ajusta el tamaño de la fuente de cada bloque para que no desborde
            cmd += ["--lua-filter", str(filtro)]
    if not a.sin_indice:
        cmd += ["--toc", "--toc-depth=1"]
    if html:
        cmd += ["--embed-resources", "--self-contained"]
    else:
        cmd += [f"--pdf-engine={motor}", "--number-sections"]

    print(f"[pandoc] {Path(pandoc).name}  [motor] {motor or 'html'}")
    print(f"[doc]    {len(ficheros)} documentos → {salida}")
    print(f"[ia]     modelos recopilados: {', '.join(MODELOS_IA) or '(ninguno)'}")
    r = subprocess.run(cmd, cwd=str(RAIZ), capture_output=True, text=True, encoding="utf-8")
    if not a.conservar_md:
        temp.unlink(missing_ok=True)

    errores: list[str] = []
    faltan: set[str] = set()
    following = False          # continuidad de un aviso multilinea de MiKTeX
    for l in (r.stderr or "").splitlines():
        if not l.strip():
            continue
        if "Missing character" in l:
            faltan.add(l.split("no ", 1)[1].split(" in font", 1)[0])
            following = False
        elif "requested release" in l or "but only release" in l:
            # MiKTeX avisa de que su LaTeX es mas viejo que el que pide pandoc
            following = True
        elif following and not l.startswith("["):
            continue
        else:
            following = False
            errores.append(l)
    if faltan:
        print("[aviso] glifos sin fuente: " + " ".join(sorted(faltan)), file=sys.stderr)
    if errores:
        print("\n".join(errores[-8:]), file=sys.stderr)
    if r.returncode != 0 or not salida.exists():
        print("[error] pandoc ha fallado", file=sys.stderr)
        return 4

    print(f"[ok] {salida}  ({salida.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
