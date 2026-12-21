#!/usr/bin/env python3
# IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next
"""Generates the PNG diagrams that illustrate the teoria/ documentation.

One diagram per document, plus two extras for the modeling
document (the modeling cycle and Monod kinetics). All are drawn with
matplotlib, in color and a common palette, so they are reproducible and
editable (they depend on no external resources nor third-party licenses).

Uso:
    python scripts/generate_diagrams.py            # generate all PNGs
    python scripts/generate_diagrams.py --output another_folder
    python scripts/generate_diagrams.py --only 03  # only keys (01-09, 04B, M0, M1, M01-M04)
    python scripts/generate_diagrams.py --lang en  # english labels

Language (--lang, default es): the diagrams can be generated with
spanish (es) or english (en) texts; in english the default destination is
theory/images/ and the figures carry a translated name. Each figure is drawn
with the string translated at draw time through _t(), so that the rest of
the script does not depend on the language.

Default output: teoria/imagenes/*.png (es) or theory/images/*.png (en),
versioned in the repo.
Requirements: matplotlib (`pip install matplotlib`).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # dump to file, no screen

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, Patch, Wedge

ROOT = Path(__file__).resolve().parent.parent

# --- Common palette and style -------------------------------------------------
C_BG = "#FFFFFF"
C_INK = "#1F2933"       # text / soft borders
C_ACCENT = "#2563EB"      # blue: essentials
C_ACCENT2 = "#0E9F6E"     # green: resource / life
C_WARN = "#D97706"      # amber: energy / warning
C_DANGER = "#DC2626"     # red: waste / death
C_MUTED = "#93A3B8"       # gray: secondary details
C_FILL = "#EEF2F7"     # box fill

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",  # contains spanish accents
        "font.size": 11,
        "text.color": C_INK,
        "axes.edgecolor": C_INK,
        "axes.labelcolor": C_INK,
        "xtick.color": C_INK,
        "ytick.color": C_INK,
        "figure.facecolor": C_BG,
        "savefig.facecolor": C_BG,
    }
)


# --- Diagram label translations (spanish -> english) ----------
# The figures always request their strings in spanish; with --lang en, _t()
# returns the english equivalent registered here. Purely symbolic strings
# (E, θ', formulas) are registered as identity to avoid warnings.
_LANG = "es"

EN_TRANSLATIONS = {
    # 01 — organization levels
    "Célula": "Cell",
    "unidad que simulamos": "the unit we simulate",
    "Tejido": "Tissue",
    "grupo de células": "group of cells",
    "Órgano": "Organ",
    "grupo de tejidos": "group of tissues",
    "Sistema": "System",
    "grupo de órganos": "group of organs",
    "Organismo": "Organism",
    "el conjunto": "the whole",
    "Niveles de organización: nos centramos en la célula":
        "Levels of organization: we focus on the cell",
    "La Fase 4 introduce tejidos: células que comparten medio":
        "Phase 4 introduces tissues: cells sharing a medium",
    # 02 — cell factory
    "La fábrica celular: los 4 subsistemas que simulamos":
        "The cell factory: the 4 subsystems we simulate",
    "FRONTERA — membrana (doc 03): entradas y salidas":
        "BOUNDARY — membrane (doc 03): inputs and outputs",
    "MOTOR\nmitocondrias\nnutriente -> energía (ATP)":
        "ENGINE\nmitochondria\nnutrient -> energy (ATP)",
    "INVENTARIO\nbiomasa (B)\nmateria para crecer":
        "INVENTORY\nbiomass (B)\nmaterial to grow",
    "CENTRAL DE MANDO\nnúcleo + ribosomas\ngenoma = vector θ":
        "CONTROL CENTER\nnucleus + ribosomes\ngenome = vector θ",
    "RESIDUOS\nlisosomas\nqué gestionar (doc 07)":
        "WASTE\nlysosomes\nwhat to manage (doc 07)",
    "nutriente": "nutrient",
    "residuo": "waste",
    "Lo demás (Golgi, RE, citoesqueleto...) no cambia el presupuesto vital":
        "The rest (Golgi, ER, cytoskeleton...) does not change the vital budget",
    # 03 — membrane and transport
    "Intercambio con el entorno a través de la membrana":
        "Exchange with the environment through the membrane",
    "ENTORNO\nmedio compartido\nS_ext, residuo W":
        "ENVIRONMENT\nshared medium\nS_ext, waste W",
    "CÉLULA\nestado interno\nE, B, θ":
        "CELL\ninternal state\nE, B, θ",
    "absorción  (Monod)": "uptake  (Monod)",
    "crece con S_ext y se satura\n-> V_max, K_s  (gasta ATP)":
        "grows with S_ext and saturates\n-> V_max, K_s  (costs ATP)",
    "CO₂ / residuo  (subproducto del metabolismo)":
        "CO₂ / waste  (metabolism byproduct)",
    "La célula responde al medio:  tasa_absorción = f(concentración_externa)":
        "The cell responds to the medium:  uptake_rate = f(external_concentration)",
    "Intercambio local y unidireccional: lo que una célula hace afecta al medio común":
        "Local, unidirectional exchange: what one cell does affects the shared medium",
    # 04 — energy budget
    "Presupuesto energético de la célula": "The cell's energy budget",
    "INGRESO\nnutriente absorbido\nx rendimiento Y":
        "INTAKE\nabsorbed nutrient\nx yield Y",
    "Mantenimiento\nm · B  (basal)": "Maintenance\nm · B  (basal)",
    "Transporte\nactivo + construcción": "Transport\nactive + construction",
    "ENERGÍA  E\nlo que sobra -> crecimiento (biomasa)\nlo que falta -> hambre":
        "ENERGY  E\nsurplus -> growth (biomass)\nshortfall -> starvation",
    "crecer  (B aumenta)": "grow  (B increases)",
    "RESIDUO  W\nCO₂ proporcional\nal metabolismo":
        "WASTE  W\nCO₂ proportional\nto metabolism",
    "Eficiencia ~30-35%: no todo el nutriente se vuelve biomasa (Y < 1)":
        "Efficiency ~30-35%: not all absorbed nutrient becomes biomass (Y < 1)",
    # 04B — glucose pathway
    "La ruta de la glucosa: de la comida al ATP":
        "The glucose pathway: from food to ATP",
    "Glucosa\n(C₆H₁₂O₆)": "Glucose\n(C₆H₁₂O₆)",
    "Piruvato": "Pyruvate",
    "Ciclo de Krebs\nNADH / FADH₂": "Krebs cycle\nNADH / FADH₂",
    "Cadena respiratoria\n≈ 26–28 ATP":
        "Electron transport\nchain\n≈ 26–28 ATP",
    "glucólisis": "glycolysis",
    "ATP neto: +2": "net ATP: +2",
    "con O₂": "with O₂",
    "electrones": "electrons",
    "Lactato\n(sin O₂: solo 2 ATP,\npero rápido)":
        "Lactate\n(without O₂: only 2 ATP,\nbut fast)",
    "sin O₂\n(fermentación)": "without O₂\n(fermentation)",
    "Balance aerobio: ≈ 30–32 ATP por glucosa":
        "Aerobic balance: ≈ 30–32 ATP per glucose",
    "Residuos:  CO₂ + H₂O": "Waste:  CO₂ + H₂O",
    "Nosotros asumiremos siempre metabolismo aerobio: todo se resume "
    "al presupuesto energético del modelo":
        "We will always assume aerobic metabolism: everything reduces to "
        "the energy budget of the model",
    # 05 — central dogma and theta
    "Del ADN a la función: el dogma central (y su análogo en el modelo)":
        "From DNA to function: the central dogma (and its analogue in the model)",
    "ADN\ninstrucciones\n(doble hélice)":
        "DNA\ninstructions\n(double helix)",
    "ARN\ncopia que sale\na trabajar":
        "RNA\na copy that leaves\nto work",
    "PROTEÍNA\nhace el trabajo\n(enzimas, estructura)":
        "PROTEIN\ndoes the work\n(enzymes, structure)",
    "transcripción": "transcription",
    "traducción": "translation",
    "EN EL MODELO (T2):  no simulamos bases ni proteínas.\n"
    "Cada célula lleva un vector de parámetros  θ = (θ₁, …, θₙ)\n"
    "que hace de genotipo: se hereda y muta en la división.":
        "IN THE MODEL (T2):  we do not simulate bases or proteins.\n"
        "Each cell carries a parameter vector  θ = (θ₁, …, θₙ)\n"
        "acting as its genotype: inherited and mutated at division.",
    "simplificación": "simplification",
    # 06 — cell cycle
    "G1\ncrece": "G1\ngrows",
    "S\ncopia\nADN": "S\ncopies\nDNA",
    "G2\nprepara": "G2\nprepares",
    "M\ndivide": "M\ndivides",
    "ciclo": "cell",
    "celular": "cycle",
    "INTERFASE = G1+S+G2": "INTERPHASE = G1+S+G2",
    "El ciclo celular y la división": "The cell cycle and division",
    "En el simulador: la división es condicional (E ≥ umbral) y reparte "
    "biomasa/energía entre 2 hijas":
        "In the simulator: division is conditional (E ≥ threshold) and splits "
        "biomass/energy between 2 daughters",
    # 07 — homeostasis and death
    "Regular el estado interno y decidir cuándo morir":
        "Regulating the internal state and deciding when to die",
    "HOMEOSTASIS — umbrales y realimentación\n"
    "poca energía -> prioridad a mantenimiento sobre crecimiento\n"
    "mucho residuo -> se frena el metabolismo":
        "HOMEOSTASIS — thresholds and feedback\n"
        "low energy -> maintenance prioritized over growth\n"
        "high waste -> metabolism is slowed",
    "APOPTOSIS\nmuerte programada, limpia\nla biomasa se RECICLA al medio":
        "APOPTOSIS\nprogrammed, clean death\nbiomass is RECYCLED into the medium",
    "NECROSIS\nmuerte traumática, sucia\nla biomasa se vuelve RESIDUO tóxico":
        "NECROSIS\ntraumatic, dirty death\nbiomass becomes toxic WASTE",
    "E < E_min sostenida": "E < E_min sustained",
    "W ≥ W_toxic  /  daño agudo": "W ≥ W_toxic  /  acute damage",
    "La necrosis crea realimentación negativa: más muerte -> más residuo -> "
    "más muerte (ciclos de colapso, Fase 2)":
        "Necrosis creates negative feedback: more death -> more waste -> "
        "more death (collapse cycles, Phase 2)",
    # 08 — mutation and variation
    "La mutación como perturbación gaussiana   θ' = θ + ε":
        "Mutation as Gaussian perturbation   θ' = θ + ε",
    "perturbación  ε": "perturbation  ε",
    "densidad": "density",
    "Trade-off: tasa de mutación  p_m": "Trade-off: mutation rate  p_m",
    "calidad media de las hijas": "mean daughter quality",
    "muy baja:\napenas variación": "very low:\nalmost no variation",
    "muy alta:\ncarga mutacional": "very high:\nmutational load",
    "La mutación es aleatoria respecto a la necesidad; la adaptación surge "
    "después, por selección diferencial (Fase 3)":
        "Mutation is random with respect to need; adaptation emerges "
        "afterwards, via differential selection (Phase 3)",
    # 09 — generic cell
    "Estados de la célula genérica y sus transiciones":
        "States of the generic cell and its transitions",
    "CRECE\nacumula E y B": "GROWS\naccumulates E and B",
    "SE DIVIDE\nE ≥ E_div, B ≥ B_min": "DIVIDES\nE ≥ E_div, B ≥ B_min",
    "2 HIJAS\nθ heredado ± mutación": "2 DAUGHTERS\ninherited θ ± mutation",
    "HAMBRE\ningreso < mantenimiento": "STARVING\nintake < maintenance",
    "MUERE\napoptosis (recicla) / necrosis (contamina)":
        "DIES\napoptosis (recycles) / necrosis (contaminates)",
    "las hijas vuelven a CRECE": "the daughters return to GROWING",
    "E < E_min\nsostenida": "E < E_min\nsustained",
    "Estrés:  W ≥ W_toxic frena el metabolismo y empuja hacia la muerte":
        "Stress:  W ≥ W_toxic slows metabolism and pushes toward death",
    "Flujo central:  CRECE -> SE DIVIDE -> (hijas) CRECE;  la caida a "
    "HAMBRE/MUERE la provoca el presupuesto energetico":
        "Central flow:  GROWS -> DIVIDES -> (daughters) GROWS;  falling into "
        "STARVING/DIES is driven by the energy budget",
    # M0 — modeling cycle
    "El ciclo de modelización (se repite por fase)":
        "The modeling cycle (repeated per phase)",
    "Observación\nbiológica": "Biological\nobservation",
    "Hipótesis\nmatemática": "Mathematical\nhypothesis",
    "Simulación\n(Euler/RK4)": "Simulation\n(Euler/RK4)",
    "Comparación\ncon datos": "Comparison\nwith data",
    "Ajuste /\nrechazo": "Adjust /\nreject",
    "No se avanza de fase sin cerrar el anterior":
        "No phase advances without closing the previous one",
    # M1 — Monod kinetics
    r"$\mu_{max}$ (saturación)": r"$\mu_{max}$ (saturation)",
    r"$K_s$:  S con $\mu=\mu_{max}/2$": r"$K_s$:  S where $\mu=\mu_{max}/2$",
    "concentración de recurso  S": "resource concentration  S",
    "tasa  $\\mu(S)$": "rate  $\\mu(S)$",
    "Cinética de Monod: crece y se satura": "Monod kinetics: growth that saturates",
    "Lineal en S pequeña, saturada en μ_max, medida experimentalmente desde 1949":
        "Linear for small S, saturating at μ_max, measured experimentally since 1949",
    # M01 — ODE system
    "Sistema de EDO — una célula (Fase 1)": "ODE system — one cell (Phase 1)",
    "MEDIO\nrecurso  S": "MEDIUM\nresource  S",
    "Energía  E": "Energy  E",
    "Residuo  W": "Waste  W",
    "asimilación\nY·μ(S)·E": "assimilation\nY·μ(S)·E",
    "mantenimiento\nm·E": "maintenance\nm·E",
    "consumo\n(1/Y)·μ(S)·E": "consumption\n(1/Y)·μ(S)·E",
    "producción de residuo\n(Yw/Y)·μ(S)·E": "waste production\n(Yw/Y)·μ(S)·E",
    "eliminación\nδ·W": "removal\nδ·W",
    "muerte si  E < E_min": "dies if  E < E_min",
    "muerte si  W > W_toxic": "dies if  W > W_toxic",
    "se divide si  E > E_div": "divides if  E > E_div",
    "Estados (E, S, W):   dE/dt = Y·μ(S)·E − m·E        "
    "dS/dt = (asimilación) − consumo        dW/dt = producción − δ·W":
        "States (E, S, W):   dE/dt = Y·μ(S)·E − m·E        "
        "dS/dt = (assimilation) − consumption        dW/dt = production − δ·W",
    # M02 — chemostat
    "Población en quimiosostat (Fase 2)": "Population in a chemostat (Phase 2)",
    "reactor": "reactor",
    "S_in\nrecurso fresco": "S_in\nfresh resource",
    "salida\nD·(S_in−S)": "outflow\nD·(S_in−S)",
    "POBLACIÓN  N\nS: D·(S_in−S) entra\nW se acumula":
        "POPULATION  N\nS: D·(S_in−S) enters\nW accumulates",
    "residuo  W": "waste  W",
    "D = tasa de dilución\nK_car = capacidad de carga":
        "D = dilution rate\nK_car = carrying capacity",
    "N = 0 inestable": "N = 0 unstable",
    "N = K_car estable": "N = K_car stable",
    "dN/dt vs N  ·  equilibrios": "dN/dt vs N  ·  equilibria",
    # equations (identity: purely symbolic)
    "dN/dt = μ(S)(1 − N/K_car)N − μ_death(W)·N\n"
    "dS/dt = D(S_in − S) − (1/Y)·μ(S)·N":
        "dN/dt = μ(S)(1 − N/K_car)N − μ_death(W)·N\n"
        "dS/dt = D(S_in − S) − (1/Y)·μ(S)·N",
    # M03 — division and mutation
    "División y mutación (Fase 3)": "Division and mutation (Phase 3)",
    "madre\nθ": "mother\nθ",
    "se divide en 2 hijas": "splits into 2 daughters",
    "p_m: mutación": "p_m: mutation",
    "θ' = θ + ε\nε ~ N(0, σ²)\ncon prob. p_m":
        "θ' = θ + ε\nε ~ N(0, σ²)\nwith prob. p_m",
    "derivado genético (drift) de un parámetro  μ_max":
        "genetic drift of one parameter  μ_max",
    "generación 1": "generation 1",
    "generación 4": "generation 4",
    "recurso abundante ->\ngana la rápida (μ_max alto)\nrecurso escaso -> gana la\n"
    "eficiente (K_s bajo)":
        "abundant resource ->\nthe fast one wins (high μ_max)\nscarce resource -> the\n"
        "efficient one wins (low K_s)",
    # M04 — space and diffusion
    "foco de\nrecurso S": "resource\nsource S",
    "Espacio, difusión y tipos celulares (Fase 4)":
        "Space, diffusion and cell types (Phase 4)",
    "genérica (μ_max, K_s medios)": "generic (mid μ_max, K_s)",
    "epitelial (K_s bajo)": "epithelial (low K_s)",
    "muscular (μ_max alto)": "muscle (high μ_max)",
    "glándula (produce residuo)": "gland (produces waste)",
    "recurso difunde hacia células": "resource diffuses toward cells",
    "residuo difunde hacia fuera": "waste diffuses outward",
    "perfiles celulares": "cell profiles",
    "recurso S": "resource S",
    # purely symbolic strings (identity): avoid false warnings
    "E": "E",
    "θ'": "θ'",
}

# Filename (without extension) of each figure in english; must match
# the paths referenced by the theory/ markdowns (../images/...).
EN_FILENAMES = {
    "01-niveles-organizacion": "01-organization-levels",
    "02-subsistemas-fabrica": "02-factory-subsystems",
    "03-flujos-membrana": "03-membrane-flows",
    "04-balance-energetico": "04-energy-budget",
    "04-ruta-glucosa": "04-glucose-pathway",
    "05-dogma-central-theta": "05-central-dogma-theta",
    "06-ciclo-celular": "06-cell-cycle",
    "07-homeostasis-muerte": "07-homeostasis-death",
    "08-mutacion-gaussiana": "08-gaussian-mutation",
    "09-estados-celula-generic": "09-generic-cell-states",
    "M00-ciclo-modelizacion": "M00-modeling-cycle",
    "M00-cinetica-monod": "M00-monod-kinetics",
    "M01-sistema-ode": "M01-ode-system",
    "M02-quimiosostat": "M02-chemostat",
    "M03-mutacion-lineaje": "M03-mutation-lineage",
    "M04-espacio-difusion": "M04-space-diffusion",
}


def _t(text: str) -> str:
    """Returns the string in the active language (default: spanish)."""
    if _LANG == "es" or not text:
        return text
    trad = EN_TRANSLATIONS.get(text)
    if trad is None:
        print(f"[warning] missing EN translation for: {text!r}", file=sys.stderr)
        return text
    return trad


def _canvas(width: float = 8.0, height: float = 5.0):
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_axis_off()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    return fig, ax


def _box(ax, x, y, w, h, text, fc=C_FILL, ec=C_MUTED, fs=10,
          weight="normal", radius=3, text_color=C_INK):
    text = _t(text)
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.6,rounding_size={radius}",
        linewidth=1.4, facecolor=fc, edgecolor=ec, zorder=2,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight=weight, color=text_color, zorder=3)
    return box


def _arrow(ax, p1, p2, color=C_ACCENT, lw=2.0, rad=0.0, ls="-"):
    arrow = FancyArrowPatch(
        p1, p2, arrowstyle="-|>", linewidth=lw, color=color,
        connectionstyle=f"arc3,rad={rad}", linestyle=ls,
        mutation_scale=16, zorder=4, shrinkA=2, shrinkB=2,
    )
    ax.add_patch(arrow)
    return arrow


def _label(ax, x, y, text, color=C_INK, fs=9, weight="normal",
            ha="center", va="center", rot=0):
    ax.text(x, y, _t(text), color=color, fontsize=fs, fontweight=weight,
            ha=ha, va=va, rotation=rot, zorder=5)


# ===========================================================================
# 01 — What a cell is: levels of organization
# ===========================================================================
def fig_01():
    fig, ax = _canvas(9.5, 4.0)
    levels = [
        ("Célula", "unidad que simulamos", C_ACCENT2),
        ("Tejido", "grupo de células", C_ACCENT),
        ("Órgano", "grupo de tejidos", C_WARN),
        ("Sistema", "grupo de órganos", C_DANGER),
        ("Organismo", "el conjunto", C_MUTED),
    ]
    w, gap = 17.0, 2.4
    total = len(levels) * w + (len(levels) - 1) * gap
    x = (100 - total) / 2
    for i, (nom, sub, col) in enumerate(levels):
        _box(ax, x, 42, w, 26, "", fc=col, ec=col)
        ax.text(x + w / 2, 58, _t(nom), ha="center", va="center", fontsize=11,
                fontweight="bold", color="white", zorder=3)
        ax.text(x + w / 2, 49, _t(sub), ha="center", va="center", fontsize=8,
                color="white", zorder=3)
        if i < len(levels) - 1:
            _arrow(ax, (x + w + 0.2, 55), (x + w + gap - 0.2, 55),
                    color=C_MUTED, lw=1.8)
        x += w + gap
    _label(ax, 50, 82, "Niveles de organización: nos centramos en la célula",
            fs=13, weight="bold")
    _label(ax, 50, 24, "La Fase 4 introduce tejidos: células que comparten medio",
            fs=9.5, color=C_MUTED)
    return fig


# ===========================================================================
# 02 — Organelles: the cell as a factory (subsystems we simulate)
# ===========================================================================
def fig_02():
    fig, ax = _canvas(9, 5.4)
    _label(ax, 50, 95, "La fábrica celular: los 4 subsistemas que simulamos",
            fs=13, weight="bold")

    membrana = FancyBboxPatch((2, 10), 96, 76, boxstyle="round,pad=1,rounding_size=6",
                              linewidth=2.4, facecolor="none", edgecolor=C_ACCENT, zorder=1)
    ax.add_patch(membrana)
    _label(ax, 50, 81.5, "FRONTERA — membrana (doc 03): entradas y salidas",
            fs=9.5, color=C_ACCENT, weight="bold")

    _box(ax, 12, 52, 34, 18, "MOTOR\nmitocondrias\nnutriente -> energía (ATP)",
          fc="#FEF3C7", ec=C_WARN, fs=9.5, weight="bold")
    _box(ax, 54, 52, 34, 18, "INVENTARIO\nbiomasa (B)\nmateria para crecer",
          fc="#D1FAE5", ec=C_ACCENT2, fs=9.5, weight="bold")
    _box(ax, 12, 22, 34, 20, "CENTRAL DE MANDO\nnúcleo + ribosomas\ngenoma = vector θ",
          fc="#DBEAFE", ec=C_ACCENT, fs=9.5, weight="bold")
    _box(ax, 54, 22, 34, 20, "RESIDUOS\nlisosomas\nqué gestionar (doc 07)",
          fc="#FEE2E2", ec=C_DANGER, fs=9.5, weight="bold")

    _arrow(ax, (46, 61), (54, 61), color=C_WARN, lw=2.2)
    _label(ax, 50, 65, "E", fs=10, color=C_WARN, weight="bold")

    _arrow(ax, (3.8, 61), (12, 61), color=C_ACCENT2, lw=2.2)
    _label(ax, 3.8, 65.8, "nutriente", fs=8.5, color=C_ACCENT2, ha="left")
    _arrow(ax, (88, 32), (96.2, 32), color=C_DANGER, lw=2.2)
    _label(ax, 96.2, 36.8, "residuo", fs=8.5, color=C_DANGER, ha="right")

    _label(ax, 50, 6, "Lo demás (Golgi, RE, citoesqueleto...) no cambia el presupuesto vital",
            fs=9, color=C_MUTED)
    return fig


# ===========================================================================
# 03 — Membrane and transport: flows across the boundary
# ===========================================================================
def fig_03():
    fig, ax = _canvas(9, 5.2)
    _label(ax, 50, 95, "Intercambio con el entorno a través de la membrana",
            fs=13, weight="bold")

    _box(ax, 1.5, 38, 22, 30, "ENTORNO\nmedio compartido\nS_ext, residuo W",
          fc="#EFF6FF", ec=C_ACCENT, fs=9.5)
    _box(ax, 76.5, 38, 22, 30, "CÉLULA\nestado interno\nE, B, θ",
          fc="#ECFDF5", ec=C_ACCENT2, fs=9.5)

    _arrow(ax, (24.5, 60), (75.5, 60), color=C_ACCENT2, lw=2.6)
    _label(ax, 50, 66, "absorción  (Monod)", fs=10, color=C_ACCENT2, weight="bold")
    _label(ax, 50, 55, "crece con S_ext y se satura\n-> V_max, K_s  (gasta ATP)",
            fs=8.5, color=C_INK)

    _arrow(ax, (75.5, 45), (24.5, 45), color=C_DANGER, lw=2.2)
    _label(ax, 50, 40, "CO₂ / residuo  (subproducto del metabolismo)",
            fs=9, color=C_DANGER)

    _label(ax, 50, 22, "La célula responde al medio:  tasa_absorción = f(concentración_externa)",
            fs=9.5, weight="bold")
    _label(ax, 50, 12, "Intercambio local y unidireccional: lo que una célula hace afecta al medio común",
            fs=8.5, color=C_MUTED)
    return fig


# ===========================================================================
# 04 — Metabolism: energy budget (intake vs spending)
# ===========================================================================
def fig_04():
    fig, ax = _canvas(9, 5.2)
    _label(ax, 50, 95, "Presupuesto energético de la célula", fs=13, weight="bold")

    _box(ax, 4, 55, 26, 22, "INGRESO\nnutriente absorbido\nx rendimiento Y",
          fc="#D1FAE5", ec=C_ACCENT2, fs=9.5, weight="bold")
    _box(ax, 40, 72, 27, 16, "Mantenimiento\nm · B  (basal)",
          fc="#FEE2E2", ec=C_DANGER, fs=9)
    _box(ax, 70, 72, 26, 16, "Transporte\nactivo + construcción",
          fc="#FEE2E2", ec=C_DANGER, fs=9)
    _box(ax, 40, 40, 56, 22,
          "ENERGÍA  E\nlo que sobra -> crecimiento (biomasa)\nlo que falta -> hambre",
          fc="#FEF3C7", ec=C_WARN, fs=10, weight="bold")

    _arrow(ax, (30, 66), (40, 60), color=C_ACCENT2, lw=2.4)
    _arrow(ax, (53, 72), (58, 62), color=C_DANGER, lw=2.0)
    _arrow(ax, (83, 72), (72, 62), color=C_DANGER, lw=2.0)
    _arrow(ax, (68, 40), (68, 30), color=C_ACCENT, lw=2.2)
    _label(ax, 68, 26.5, "crecer  (B aumenta)", fs=9, color=C_ACCENT)

    _box(ax, 4, 20, 26, 16, "RESIDUO  W\nCO₂ proporcional\nal metabolismo",
          fc="#FEE2E2", ec=C_DANGER, fs=9)
    _arrow(ax, (30, 60), (17, 36), color=C_DANGER, lw=1.8, ls="--", rad=0.15)

    _label(ax, 50, 8, "Eficiencia ~30-35%: no todo el nutriente se vuelve biomasa (Y < 1)",
            fs=9, color=C_MUTED)
    return fig


# ===========================================================================
# 04b — Metabolism: the glucose pathway (simplified scheme)
# ===========================================================================
def fig_04b():
    fig, ax = _canvas(9.5, 5.0)
    _label(ax, 50, 95, "La ruta de la glucosa: de la comida al ATP",
            fs=13, weight="bold")

    _box(ax, 2, 62, 13.5, 15, "Glucosa\n(C₆H₁₂O₆)", fc="#D1FAE5", ec=C_ACCENT2,
          fs=10, weight="bold")
    _box(ax, 27.5, 62, 11.5, 15, "Piruvato", fc="#DBEAFE", ec=C_ACCENT, fs=10)
    _box(ax, 48, 62, 17, 15, "Ciclo de Krebs\nNADH / FADH₂", fc="#DBEAFE",
          ec=C_ACCENT, fs=9.5)
    _box(ax, 74, 62, 24, 15, "Cadena respiratoria\n≈ 26–28 ATP", fc="#FEF3C7",
          ec=C_WARN, fs=9.5, weight="bold")

    _arrow(ax, (17, 69.5), (26, 69.5), color=C_ACCENT2, lw=2.2)
    _label(ax, 21.5, 74.5, "glucólisis", fs=8.5)
    _label(ax, 21.5, 65, "ATP neto: +2", fs=7.5, color=C_ACCENT2)
    _arrow(ax, (39.5, 69.5), (47.5, 69.5), color=C_ACCENT, lw=2.2)
    _label(ax, 43.5, 74, "con O₂", fs=8.5)
    _arrow(ax, (65.5, 69.5), (73.5, 69.5), color=C_WARN, lw=2.2)
    _label(ax, 69.5, 74, "electrones", fs=8.5)

    _box(ax, 3, 20, 25, 17, "Lactato\n(sin O₂: solo 2 ATP,\npero rápido)",
          fc="#FEF3C7", ec=C_WARN, fs=8.5)
    _arrow(ax, (10, 62), (10, 37), color=C_MUTED, lw=1.8, ls="--")
    _label(ax, 14, 49, "sin O₂\n(fermentación)", fs=8.5, color=C_MUTED, ha="left")

    _label(ax, 52, 50, "Balance aerobio: ≈ 30–32 ATP por glucosa",
            fs=10.5, weight="bold", color=C_ACCENT2)

    _box(ax, 62, 20, 36, 15, "Residuos:  CO₂ + H₂O", fc="#FEE2E2",
          ec=C_DANGER, fs=10, weight="bold")
    _arrow(ax, (86, 62), (86, 35), color=C_DANGER, lw=1.8)

    _label(ax, 50, 7, "Nosotros asumiremos siempre metabolismo aerobio: todo se resume "
                       "al presupuesto energético del modelo", fs=9, color=C_MUTED)
    return fig


# ===========================================================================
# 05 — DNA, genes and proteins: the central dogma and theta
# ===========================================================================
def fig_05():
    fig, ax = _canvas(9, 4.6)
    _label(ax, 50, 93, "Del ADN a la función: el dogma central (y su análogo en el modelo)",
            fs=12.5, weight="bold")

    _box(ax, 5, 55, 24, 20, "ADN\ninstrucciones\n(doble hélice)",
          fc="#DBEAFE", ec=C_ACCENT, fs=9.5, weight="bold")
    _box(ax, 38, 55, 24, 20, "ARN\ncopia que sale\na trabajar",
          fc="#E0E7FF", ec=C_ACCENT, fs=9.5)
    _box(ax, 71, 55, 24, 20, "PROTEÍNA\nhace el trabajo\n(enzimas, estructura)",
          fc="#D1FAE5", ec=C_ACCENT2, fs=9.5, weight="bold")
    _arrow(ax, (29, 65), (38, 65), color=C_ACCENT, lw=2.2)
    _label(ax, 33.5, 79.5, "transcripción", fs=8, color=C_ACCENT)
    _arrow(ax, (62, 65), (71, 65), color=C_ACCENT2, lw=2.2)
    _label(ax, 66.5, 79.5, "traducción", fs=8, color=C_ACCENT2)

    _box(ax, 20, 18, 60, 22,
          "EN EL MODELO (T2):  no simulamos bases ni proteínas.\n"
          "Cada célula lleva un vector de parámetros  θ = (θ₁, …, θₙ)\n"
          "que hace de genotipo: se hereda y muta en la división.",
          fc="#FEF3C7", ec=C_WARN, fs=9.5)
    _arrow(ax, (50, 55), (50, 40), color=C_MUTED, lw=2.0, ls="--")
    _label(ax, 52.5, 47.5, "simplificación", fs=8.5, color=C_MUTED, ha="left")
    return fig


# ===========================================================================
# 06 — Cell cycle: the ring of phases
# ===========================================================================
def fig_06():
    fig, ax = plt.subplots(figsize=(6.4, 6.0))
    ax.set_axis_off()
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.4, 1.35)
    ax.set_aspect("equal")

    r_ext, r_int = 1.0, 0.62
    fases = [
        ("G1\ncrece", 90, 200, C_ACCENT2),
        ("S\ncopia\nADN", 200, 280, C_ACCENT),
        ("G2\nprepara", 280, 330, C_WARN),
        ("M\ndivide", 330, 450, C_DANGER),
    ]
    for nom, a0, a1, col in fases:
        ax.add_patch(Wedge((0, 0), r_ext, a0, a1, width=r_ext - r_int,
                           facecolor=col, edgecolor="white", linewidth=2, alpha=0.92))
        amed = np.deg2rad((a0 + a1) / 2)
        rm = (r_ext + r_int) / 2 + 0.02  # radial nudge: balances labels of 1 vs 2 lines
        ax.text(rm * np.cos(amed), rm * np.sin(amed), _t(nom), ha="center", va="center",
                fontsize=9, fontweight="bold", color="white")

    for a in (0, 90, 180, 270):
        ar = np.deg2rad(a)
        x0, y0 = (r_ext + 0.1) * np.cos(ar), (r_ext + 0.1) * np.sin(ar)
        x1, y1 = (r_ext + 0.1) * np.cos(ar + 0.18), (r_ext + 0.1) * np.sin(ar + 0.18)
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=C_INK, lw=1.6))

    ax.text(0, 0.08, _t("ciclo"), ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(0, -0.10, _t("celular"), ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(0, -0.30, _t("INTERFASE = G1+S+G2"), ha="center", va="center",
            fontsize=8.5, color=C_MUTED)

    ax.set_title(_t("El ciclo celular y la división"), fontsize=13, fontweight="bold", pad=14)
    fig.text(0.5, 0.04,
             _t("En el simulador: la división es condicional (E ≥ umbral) y reparte biomasa/energía entre 2 hijas"),
             ha="center", fontsize=8.5, color=C_MUTED)
    return fig


# ===========================================================================
# 07 — Homeostasis and death: the two switches
# ===========================================================================
def fig_07():
    fig, ax = _canvas(9, 5.0)
    _label(ax, 50, 94, "Regular el estado interno y decidir cuándo morir",
            fs=13, weight="bold")

    _box(ax, 8, 62, 84, 20,
          "HOMEOSTASIS — umbrales y realimentación\n"
          "poca energía -> prioridad a mantenimiento sobre crecimiento\n"
          "mucho residuo -> se frena el metabolismo",
          fc="#EFF6FF", ec=C_ACCENT, fs=9.5)

    _box(ax, 8, 30, 40, 24, "APOPTOSIS\nmuerte programada, limpia\nla biomasa se RECICLA al medio",
          fc="#D1FAE5", ec=C_ACCENT2, fs=9.5, weight="bold")
    _box(ax, 52, 30, 40, 24, "NECROSIS\nmuerte traumática, sucia\nla biomasa se vuelve RESIDUO tóxico",
          fc="#FEE2E2", ec=C_DANGER, fs=9.5, weight="bold")

    _label(ax, 28, 24, "E < E_min sostenida", fs=9, weight="bold")
    _label(ax, 72, 24, "W ≥ W_toxic  /  daño agudo", fs=9, weight="bold")
    _arrow(ax, (28, 30), (28, 26), color=C_ACCENT2, lw=1.8)
    _arrow(ax, (72, 30), (72, 26), color=C_DANGER, lw=1.8)

    _label(ax, 50, 12, "La necrosis crea realimentación negativa: más muerte -> más residuo -> más muerte (ciclos de colapso, Fase 2)",
            fs=8.5, color=C_MUTED)
    return fig


# ===========================================================================
# 08 — Mutation and variation: gaussian distribution and p_m trade-off
# ===========================================================================
def fig_08():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.4))
    fig.suptitle(_t("La mutación como perturbación gaussiana   θ' = θ + ε"),
                 fontsize=13, fontweight="bold")

    ax = axes[0]
    sigma = 1.0
    x = np.linspace(-4, 4, 400)
    y = (1 / (sigma * np.sqrt(2 * np.pi))) * np.exp(-0.5 * (x / sigma) ** 2)
    ax.plot(x, y, color=C_ACCENT, lw=2.2)
    ax.fill_between(x, y, color=C_ACCENT, alpha=0.15)
    ax.axvline(0, color=C_MUTED, lw=1, ls="--")
    ax.annotate("", xy=(sigma, 0.06), xytext=(0, 0.06),
                arrowprops=dict(arrowstyle="<->", color=C_INK, lw=1.4))
    ax.text(sigma / 2, 0.10, "σ", ha="center", fontsize=11)
    ax.set_title("ε ~ N(0, σ²)", fontsize=11)
    ax.set_xlabel(_t("perturbación  ε"))
    ax.set_ylabel(_t("densidad"))
    ax.set_ylim(0, 0.45)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    ax = axes[1]
    rng = np.random.default_rng(7)
    pm = np.array([1e-4, 1e-3, 1e-2, 5e-2, 2e-1])
    fitness = 1.0 / (1.0 + 6.0 * pm) + rng.normal(0, 0.01, pm.size)
    ax.plot(pm, fitness, "o-", color=C_DANGER, lw=2.2)
    ax.set_xscale("log")
    ax.set_title(_t("Trade-off: tasa de mutación  p_m"), fontsize=11)
    ax.set_xlabel("p_m  (escala log)" if _LANG == "es" else "p_m  (log scale)")
    ax.set_ylabel(_t("calidad media de las hijas"))
    ax.set_xlim(5e-5, 5e-1)
    ax.set_ylim(0, 1.1)
    ax.text(5.5e-5, 0.80, _t("muy baja:\napenas variación"), fontsize=8, color=C_MUTED, ha="left")
    ax.text(1.6e-1, 0.30, _t("muy alta:\ncarga mutacional"), fontsize=8, color=C_MUTED, ha="right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    fig.text(0.5, 0.02,
             _t("La mutación es aleatoria respecto a la necesidad; la adaptación surge después, por selección diferencial (Fase 3)"),
             ha="center", fontsize=8.5, color=C_MUTED)
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))
    return fig


# ===========================================================================
# 09 — The generic cell: state diagram
# ===========================================================================
def fig_09():
    fig, ax = _canvas(9, 5.6)
    _label(ax, 50, 96, "Estados de la célula genérica y sus transiciones",
            fs=13, weight="bold")

    _box(ax, 6, 62, 26, 16, "CRECE\nacumula E y B", fc="#D1FAE5", ec=C_ACCENT2,
          fs=10, weight="bold")
    _box(ax, 40, 62, 24, 16, "SE DIVIDE\nE ≥ E_div, B ≥ B_min", fc="#DBEAFE",
          ec=C_ACCENT, fs=9.5, weight="bold")
    _box(ax, 70, 62, 24, 16, "2 HIJAS\nθ heredado ± mutación", fc="#E0E7FF",
          ec=C_ACCENT, fs=9)
    _box(ax, 6, 28, 26, 16, "HAMBRE\ningreso < mantenimiento", fc="#FEF3C7",
          ec=C_WARN, fs=9.5, weight="bold")
    _box(ax, 40, 28, 54, 16, "MUERE\napoptosis (recicla) / necrosis (contamina)",
          fc="#FEE2E2", ec=C_DANGER, fs=9.5, weight="bold")

    # Main flow of life
    _arrow(ax, (32, 70), (40, 70), color=C_ACCENT2, lw=2.2)
    _arrow(ax, (64, 70), (70, 70), color=C_ACCENT, lw=2.2)

    # The daughters return to GROW (loop below, without stepping on the hunger arrow)
    _arrow(ax, (82, 62), (82, 54), color=C_MUTED, lw=1.8, ls="--")
    _arrow(ax, (82, 54), (25, 54), color=C_MUTED, lw=1.8, ls="--")
    _arrow(ax, (25, 54), (25, 62), color=C_MUTED, lw=1.8, ls="--")
    _label(ax, 53, 56.5, "las hijas vuelven a CRECE", fs=8.5, color=C_MUTED)

    # Fall into hunger and death
    _arrow(ax, (13, 62), (13, 44), color=C_WARN, lw=2.2)
    _label(ax, 15.5, 53, "E < E_min\nsostenida", fs=8.5, color=C_WARN, ha="left")
    _arrow(ax, (32, 36), (40, 36), color=C_DANGER, lw=2.2)

    # Waste stress: pushes toward death
    _arrow(ax, (67, 23.5), (67, 27.5), color=C_DANGER, lw=1.8, ls="--")
    _label(ax, 67, 20, "Estrés:  W ≥ W_toxic frena el metabolismo y empuja hacia la muerte",
            fs=8.5, color=C_DANGER)

    _label(ax, 50, 8, "Flujo central:  CRECE -> SE DIVIDE -> (hijas) CRECE;  la caida a HAMBRE/MUERE la provoca el presupuesto energetico",
            fs=8.5, color=C_MUTED)
    return fig


# ===========================================================================
# M0 — Modeling cycle
# ===========================================================================
def fig_modeling_cycle():
    fig, ax = _canvas(9, 4.4)
    _label(ax, 50, 93, "El ciclo de modelización (se repite por fase)",
            fs=13, weight="bold")
    pasos = [
        ("Observación\nbiológica", C_ACCENT2),
        ("Hipótesis\nmatemática", C_ACCENT),
        ("Simulación\n(Euler/RK4)", C_WARN),
        ("Comparación\ncon datos", C_DANGER),
        ("Ajuste /\nrechazo", C_MUTED),
    ]
    w, gap = 16.5, 2.6
    total = len(pasos) * w + (len(pasos) - 1) * gap
    x = (100 - total) / 2
    for i, (nom, col) in enumerate(pasos):
        _box(ax, x, 44, w, 24, nom, fc=col, ec=col, fs=9, weight="bold",
              text_color="white")
        if i < len(pasos) - 1:
            _arrow(ax, (x + w + 0.3, 56), (x + w + gap - 0.3, 56),
                    color=C_MUTED, lw=1.8)
        x += w + gap
    _arrow(ax, (x - gap, 44), (6, 32), color=C_MUTED, lw=1.6, ls="--", rad=-0.25)
    _label(ax, 50, 24, "No se avanza de fase sin cerrar el anterior",
            fs=9.5, weight="bold")
    return fig


# ===========================================================================
# M1 — Monod kinetics
# ===========================================================================
def fig_monod():
    fig, ax = plt.subplots(figsize=(6.6, 4.6))
    S = np.linspace(0, 12, 500)
    mu_max, K_s = 1.0, 2.0
    mu = mu_max * S / (K_s + S)

    ax.plot(S, mu, color=C_ACCENT, lw=2.6,
            label=r"$\mu(S)=\mu_{max}\,\frac{S}{K_s+S}$")
    ax.axhline(mu_max, color=C_MUTED, lw=1.2, ls="--")
    ax.axvline(K_s, color=C_MUTED, lw=1.2, ls="--")
    ax.plot([K_s], [mu_max / 2], "o", color=C_DANGER, zorder=5)

    ax.annotate(_t(r"$\mu_{max}$ (saturación)"), xy=(9, mu_max), xytext=(6.2, mu_max * 1.04),
                fontsize=9.5, color=C_MUTED)
    ax.annotate(_t(r"$K_s$:  S con $\mu=\mu_{max}/2$"), xy=(K_s, mu_max / 2),
                xytext=(0.5, 0.88), fontsize=9.5, color=C_DANGER, ha="left",
                arrowprops=dict(arrowstyle="->", color=C_DANGER, lw=1.3))

    ax.set_xlabel(_t("concentración de recurso  S"))
    ax.set_ylabel(_t("tasa  $\\mu(S)$"))
    ax.set_title(_t("Cinética de Monod: crece y se satura"), fontsize=12.5, fontweight="bold")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.15)
    ax.grid(True, alpha=0.25)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="lower right", frameon=False, fontsize=10)
    fig.text(0.5, 0.02,
             _t("Lineal en S pequeña, saturada en μ_max, medida experimentalmente desde 1949"),
             ha="center", fontsize=8.5, color=C_MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


# ===========================================================================
# M01 — ODE system: state variables and rates (Phase 1)
# ===========================================================================
def fig_m01():
    fig, ax = _canvas(9.5, 6.2)
    _label(ax, 50, 96, "Sistema de EDO — una célula (Fase 1)", fs=13, weight="bold")

    # Environment -> resource
    _box(ax, 4, 56, 20, 14, "MEDIO\nrecurso  S", fc="#D1FAE5", ec=C_ACCENT2,
          fs=9.5, weight="bold")
    # State variables
    _box(ax, 40, 56, 20, 14, "Energía  E", fc="#FEF3C7", ec=C_WARN,
          fs=10.5, weight="bold")
    _box(ax, 76, 56, 20, 14, "Residuo  W", fc="#FEE2E2", ec=C_DANGER,
          fs=10.5, weight="bold")

    # dE/dt = Y·μ(S)·E − m·E   (assimilation)
    _arrow(ax, (24, 66), (40, 66), color=C_ACCENT2, lw=2.4)
    _label(ax, 32, 72, "asimilación\nY·μ(S)·E", fs=9, color=C_ACCENT2, weight="bold")

    # Maintenance: loss of E
    _arrow(ax, (46, 56), (46, 44), color=C_DANGER, lw=2.2)
    _label(ax, 44, 50, "mantenimiento\nm·E", fs=9, color=C_DANGER, ha="right")

    # Resource consumption outward (from the medium)
    _arrow(ax, (14, 56), (14, 48), color=C_MUTED, lw=2.0, ls="--")
    _label(ax, 14, 43.5, "consumo\n(1/Y)·μ(S)·E", fs=9, color=C_MUTED)

    # Waste production: from E to W
    _arrow(ax, (60, 61), (76, 61), color=C_DANGER, lw=2.0, ls="--", rad=0.18)
    _label(ax, 67, 53, "producción de residuo\n(Yw/Y)·μ(S)·E", fs=9, color=C_DANGER)

    # Removal: loss of W
    _arrow(ax, (90, 56), (90, 44), color=C_MUTED, lw=2.2)
    _label(ax, 87.5, 49, "eliminación\nδ·W", fs=9, color=C_MUTED, ha="right")

    # Conditions: death and division
    _label(ax, 27, 24, "muerte si  E < E_min", fs=9.5, color=C_DANGER, weight="bold")
    _label(ax, 50, 24, "muerte si  W > W_toxic", fs=9.5, color=C_DANGER, weight="bold")
    _label(ax, 74, 24, "se divide si  E > E_div", fs=9.5, color=C_ACCENT, weight="bold")
    _box(ax, 4, 4, 92, 14,
          "Estados (E, S, W):   dE/dt = Y·μ(S)·E − m·E        "
          "dS/dt = (asimilación) − consumo        dW/dt = producción − δ·W",
          fc="#EFF6FF", ec=C_ACCENT, fs=8.5)
    return fig


# ===========================================================================
# M02 — Population in a chemostat (Phase 2)
# ===========================================================================
def fig_m02():
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    ax.set_axis_off()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    _label(ax, 50, 96, "Población en quimiosostat (Fase 2)", fs=13, weight="bold")

    # --- reactor ---
    reactor = FancyBboxPatch((30, 32), 40, 46, boxstyle="round,pad=0.8,rounding_size=4",
                             linewidth=2.4, facecolor="#EFF6FF", edgecolor=C_ACCENT,
                             alpha=0.55, zorder=1)
    ax.add_patch(reactor)
    _label(ax, 50, 74, "reactor", fs=9.5, color=C_ACCENT, weight="bold")

    # medium in and out
    _arrow(ax, (3, 70), (30, 70), color=C_ACCENT2, lw=2.4)
    _label(ax, 16, 76, "S_in\nrecurso fresco", fs=9, color=C_ACCENT2, ha="center")
    _arrow(ax, (70, 70), (97, 70), color=C_ACCENT, lw=2.4)
    _label(ax, 84, 76, "salida\nD·(S_in−S)", fs=9, color=C_ACCENT, ha="center")

    # population and waste inside
    _box(ax, 34, 46, 32, 16, "POBLACIÓN  N\nS: D·(S_in−S) entra\nW se acumula",
          fc="#D1FAE5", ec=C_ACCENT2, fs=8.5, weight="bold")
    _arrow(ax, (50, 46), (50, 38), color=C_DANGER, lw=2.0)
    _label(ax, 47, 42, "residuo  W", fs=9, color=C_DANGER, ha="right")

    # key equations
    _box(ax, 2, 8, 64, 16,
          "dN/dt = μ(S)(1 − N/K_car)N − μ_death(W)·N\n"
          "dS/dt = D(S_in − S) − (1/Y)·μ(S)·N",
          fc="#FEF3C7", ec=C_WARN, fs=9.5, weight="bold")
    _label(ax, 34, 3.5, "D = tasa de dilución\nK_car = capacidad de carga",
            fs=8.5, color=C_MUTED)

    # --- inset: logistic parabola dN/dt vs N (free corner under the outlet) ---
    axi = ax.inset_axes([0.715, 0.27, 0.27, 0.29])
    N = np.linspace(0, 1.0, 400)
    K_car = 1.0
    axi.plot(N, N * (1 - N / K_car), color=C_ACCENT, lw=2.2)
    axi.axhline(0, color=C_MUTED, lw=1.0)
    axi.plot([0], [0], "o", ms=5, color=C_DANGER, zorder=5)
    axi.plot([K_car], [0], "o", ms=6, color=C_ACCENT2, zorder=5,
             markeredgecolor="white", markeredgewidth=1.2)
    axi.text(0.0, -0.05, _t("N = 0 inestable"), ha="left", va="top",
             fontsize=7, color=C_DANGER)
    axi.text(1.34, -0.05, _t("N = K_car estable"), ha="right", va="top",
             fontsize=7, color=C_ACCENT2)
    axi.set_xticks([])
    axi.set_yticks([])
    axi.set_xlim(-0.25, 1.35)
    axi.set_ylim(-0.12, 0.42)
    for s in ("top", "right"):
        axi.spines[s].set_visible(False)
    axi.set_title(_t("dN/dt vs N  ·  equilibrios"), fontsize=9)

    return fig


# ===========================================================================
# M03 — Division and mutation: offspring and trade-off (Phase 3)
# ===========================================================================
def fig_m03():
    fig, ax = plt.subplots(figsize=(9.0, 6.6))
    ax.set_axis_off()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal", adjustable="box")
    _label(ax, 50, 96, "División y mutación (Fase 3)", fs=13, weight="bold")

    def _cell(x, y, r, col, fc, text):
        ax.add_patch(Circle((x, y), r, linewidth=1.6, facecolor=fc,
                            edgecolor=col, zorder=3))
        ax.text(x, y, _t(text), ha="center", va="center", fontsize=8.5,
                color=C_INK, zorder=4)

    # mother division -> daughters
    _cell(50, 72, 9, C_ACCENT, "#DBEAFE", "madre\nθ")
    _arrow(ax, (42, 65), (20, 46), color=C_MUTED, lw=1.8, ls="--")
    _arrow(ax, (58, 65), (80, 46), color=C_MUTED, lw=1.8, ls="--")
    _label(ax, 50, 60, "se divide en 2 hijas", fs=8.5, color=C_MUTED)
    _cell(14, 38, 7, C_ACCENT2, "#D1FAE5", "θ'")
    _cell(86, 38, 7, C_ACCENT2, "#D1FAE5", "θ'")

    # gaussian bell next to a division (free top-left corner)
    axg = ax.inset_axes([0.02, 0.55, 0.20, 0.28])
    xg = np.linspace(-4, 4, 400)
    axg.plot(xg, np.exp(-0.5 * xg ** 2), color=C_ACCENT, lw=2.0)
    axg.fill_between(xg, np.exp(-0.5 * xg ** 2), color=C_ACCENT, alpha=0.15)
    axg.axvline(0, color=C_MUTED, lw=1, ls="--")
    axg.set_xticks([])
    axg.set_yticks([])
    axg.set_title(_t("p_m: mutación"), fontsize=9)
    for s in ("top", "right"):
        axg.spines[s].set_visible(False)
    _label(ax, 33, 51, "θ' = θ + ε\nε ~ N(0, σ²)\ncon prob. p_m", fs=9,
            color=C_ACCENT, ha="left")

    # genetic drift over 3-4 generations: μ_max axis
    _label(ax, 50, 26, "derivado genético (drift) de un parámetro  μ_max",
            fs=9.5, weight="bold")
    rng = np.random.default_rng(3)
    xs = np.array([30, 38, 47, 56])
    ys = np.array([16, 19, 15, 18]) + rng.normal(0, 0.4, 4)
    for i in range(3):
        _arrow(ax, (xs[i], ys[i]), (xs[i + 1], ys[i + 1]), color=C_ACCENT, lw=1.6)
    for xi, yi in zip(xs, ys):
        ax.add_patch(Circle((xi, yi), 1.6, facecolor=C_ACCENT, edgecolor=C_INK,
                            linewidth=0.8, zorder=4))
    _label(ax, 24, 9, "generación 1", fs=8, color=C_MUTED)
    _label(ax, 53, 9, "generación 4", fs=8, color=C_MUTED)

    # trade-off
    _box(ax, 66, 4, 32, 16,
          "recurso abundante ->\ngana la rápida (μ_max alto)\nrecurso escaso -> gana la\n"
          "eficiente (K_s bajo)",
          fc="#EFF6FF", ec=C_ACCENT, fs=8.5)
    return fig


# ===========================================================================
# M04 — Space, diffusion and cell types (Phase 4)
# ===========================================================================
def fig_m04():
    fig, ax = plt.subplots(figsize=(9.0, 6.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal", adjustable="box")

    # 2D grid (50x50 square lattice in coords 0-100)
    for gx in range(0, 101, 10):
        ax.plot([gx, gx], [25, 75], color=C_MUTED, lw=0.5, alpha=0.35, zorder=1)
    for gy in range(25, 76, 10):
        ax.plot([0, 100], [gy, gy], color=C_MUTED, lw=0.5, alpha=0.35, zorder=1)
    ax.add_patch(plt.Rectangle((0, 25), 100, 50, fill=False, edgecolor=C_MUTED,
                               linewidth=1.4, zorder=2))

    # resource gradient decaying from a focus (center 60,60 → cells at y 50/38)
    n = 60
    gx = np.linspace(0, 100, n)
    gy = np.linspace(25, 75, n)
    X, Y = np.meshgrid(gx, gy)
    fx, fy = 60.0, 60.0
    field = np.exp(-(((X - fx) ** 2 + (Y - fy) ** 2) / (2 * 22.0 ** 2)))
    grad = ax.imshow(field, extent=[0, 100, 25, 75], origin="lower",
                     cmap="Greens", alpha=0.55, zorder=0, aspect="auto")
    ax.set_aspect("equal", adjustable="box")  # imshow resets the aspect to "auto"
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_yticks([20, 40, 60])
    ax.tick_params(labelsize=8, colors=C_MUTED, length=3)
    for s in ax.spines.values():
        s.set_color(C_MUTED)
        s.set_linewidth(0.8)
    ax.text(fx, fy + 6.5, _t("foco de\nrecurso S"), ha="center", va="bottom",
            fontsize=8.5, color=C_ACCENT2, fontweight="bold", zorder=5)

    # cells (different radii, colors by profile)
    celulas = [
        (24, 58, 8.0, C_ACCENT, "BDM", "genérica"),
        (42, 44, 6.5, C_ACCENT2, "BME", "epitelial"),
        (64, 38, 7.5, C_WARN, "BDM", "muscular"),
        (84, 56, 5.5, C_DANGER, "BDG", "glándula"),
    ]
    for cx, cy, r, ecol, tag, name in celulas:
        ax.add_patch(Circle((cx, cy), r, linewidth=1.8, facecolor="white",
                            edgecolor=ecol, zorder=4))
        ax.text(cx, cy, tag, ha="center", va="center", fontsize=8,
                fontweight="bold", color=ecol, zorder=5)

    # diffusion: resource enters the cells, waste leaves them
    arrows_in = [((40, 64), (32, 61)),     # -> generic
                  ((56, 50), (48, 47)),     # -> epithelial
                  ((74, 42), (71, 40.5)),   # -> muscular
                  ((72, 58), (78.5, 57))]   # -> gland
    arrows_out = [((17.5, 54), (12.5, 47)),   # generic -> waste
                   ((37, 38), (32, 31)),        # epithelial -> waste
                   ((61, 30), (54, 27)),        # muscular -> waste
                   ((89, 52), (93, 45))]        # gland -> waste
    for (x0, y0), (x1, y1) in arrows_in:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", color=C_ACCENT, lw=1.3,
                                    alpha=0.85), zorder=4)
    for (x0, y0), (x1, y1) in arrows_out:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", color=C_DANGER, lw=1.3,
                                    alpha=0.85, ls="--"), zorder=4)

    _label(ax, 50, 97, "Espacio, difusión y tipos celulares (Fase 4)",
            fs=13, weight="bold")

    # profile and flow legend (below the grid, free corner)
    perfiles = [
        (C_ACCENT, "genérica (μ_max, K_s medios)"),
        (C_ACCENT2, "epitelial (K_s bajo)"),
        (C_WARN, "muscular (μ_max alto)"),
        (C_DANGER, "glándula (produce residuo)"),
        (C_ACCENT, None),
        (C_DANGER, None),
    ]
    handles = []
    for col, text in perfiles:
        if text:
            handles.append(Patch(facecolor="white", edgecolor=col, lw=1.6,
                                 label=_t(text)))
        elif col == C_ACCENT:
            handles.append(Line2D([0], [0], color=C_ACCENT, lw=1.3,
                                  label=_t("recurso difunde hacia células")))
        else:
            handles.append(Line2D([0], [0], color=C_DANGER, lw=1.3, ls="--",
                                  label=_t("residuo difunde hacia fuera")))
    lg = ax.legend(handles=handles, loc="upper left", fontsize=7.5, frameon=True,
                   facecolor="white", edgecolor=C_MUTED, framealpha=0.95,
                   bbox_to_anchor=(-0.005, 0.225), title=_t("perfiles celulares"),
                   title_fontsize=8)
    lg.get_frame().set_linewidth(0.8)
    cb = fig.colorbar(grad, ax=ax, fraction=0.04, pad=0.02,
                      ticks=[0.0, 0.25, 0.5, 0.75, 1.0])
    cb.ax.set_ylim(-0.03, 1.06)  # margin: keep ticks 0.00 and 1.00 from being clipped
    cb.set_label(_t("recurso S"), fontsize=9)
    cb.ax.tick_params(labelsize=8)
    return fig


# ===========================================================================
# Registry and run
# ===========================================================================
DIAGRAMS = {
    "01": ("01-niveles-organizacion", fig_01),
    "02": ("02-subsistemas-fabrica", fig_02),
    "03": ("03-flujos-membrana", fig_03),
    "04": ("04-balance-energetico", fig_04),
    "04B": ("04-ruta-glucosa", fig_04b),
    "05": ("05-dogma-central-theta", fig_05),
    "06": ("06-ciclo-celular", fig_06),
    "07": ("07-homeostasis-muerte", fig_07),
    "08": ("08-mutacion-gaussiana", fig_08),
    "09": ("09-estados-celula-generic", fig_09),
    "M0": ("M00-ciclo-modelizacion", fig_modeling_cycle),
    "M1": ("M00-cinetica-monod", fig_monod),
    "M01": ("M01-sistema-ode", fig_m01),
    "M02": ("M02-quimiosostat", fig_m02),
    "M03": ("M03-mutacion-lineaje", fig_m03),
    "M04": ("M04-espacio-difusion", fig_m04),
}


def main() -> int:
    global _LANG
    p = argparse.ArgumentParser(
        description="Generates the diagrams for teoria/ (or theory/ with --lang en).")
    p.add_argument("--output", default=None,
                   help="Destination folder (default: teoria/imagenes in es, theory/images in en)")
    p.add_argument("--only", nargs="*", default=None,
                   help="Keys to generate (e.g. 01 03 M1)")
    p.add_argument("--format", default="png", choices=["png", "svg", "pdf"])
    p.add_argument("--lang", default="es", choices=["es", "en"],
                   help="Language of the diagram labels (default: es)")
    a = p.parse_args()

    _LANG = a.lang
    if a.output:
        dest = Path(a.output)
    elif a.lang == "en":
        dest = ROOT / "theory" / "images"
    else:
        dest = ROOT / "teoria" / "imagenes"
    dest.mkdir(parents=True, exist_ok=True)

    keys = a.only or list(DIAGRAMS)
    generated = 0
    for key in keys:
        if key not in DIAGRAMS:
            print(f"[warning] unknown key: {key}", file=sys.stderr)
            continue
        name, func = DIAGRAMS[key]
        if a.lang == "en":
            name = EN_FILENAMES[name]
        fig = func()
        path = dest / f"{name}.{a.format}"
        fig.savefig(path, dpi=200, bbox_inches="tight")
        plt.close(fig)
        print(f"[ok] {path.relative_to(ROOT)}")
        generated += 1

    print(f"\n{generated} diagram(s) generated in {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())