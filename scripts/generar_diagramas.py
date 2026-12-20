#!/usr/bin/env python3
"""Genera los diagramas (PNG) que ilustran la documentacion de teoria/.

Un diagrama por documento, mas dos extras para el documento de modelizacion
(el ciclo de modelizacion y la cinetica de Monod). Todos se dibujan con
matplotlib, en color y con una paleta comun, de modo que son reproducibles y
editables (no dependen de recursos externos ni de licencias de terceros).

Uso:
    python scripts/generar_diagramas.py            # genera todos los PNG
    python scripts/generar_diagramas.py --salida otra_carpeta
    python scripts/generar_diagramas.py --solo 03  # solo algunas claves (01-09, 04B, M0, M1)

Salida por defecto: teoria/imagenes/*.png  (versionadas en el repo).
Requisitos: matplotlib (`pip install matplotlib`).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # volcado a fichero, sin pantalla

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Wedge

RAIZ = Path(__file__).resolve().parent.parent

# --- Paleta y estilo comun -------------------------------------------------
C_FONDO = "#FFFFFF"
C_TINTA = "#1F2933"       # texto / bordes suaves
C_ACENTO = "#2563EB"      # azul: lo esencial
C_ACENTO2 = "#0E9F6E"     # verde: recurso / vida
C_ALERTA = "#D97706"      # ambar: energia / aviso
C_PELIGRO = "#DC2626"     # rojo: residuo / muerte
C_SUAVE = "#93A3B8"       # gris: detalles secundarios
C_RELLENO = "#EEF2F7"     # relleno de cajas

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",  # contiene los acentos del espanol
        "font.size": 11,
        "text.color": C_TINTA,
        "axes.edgecolor": C_TINTA,
        "axes.labelcolor": C_TINTA,
        "xtick.color": C_TINTA,
        "ytick.color": C_TINTA,
        "figure.facecolor": C_FONDO,
        "savefig.facecolor": C_FONDO,
    }
)


def _lienzo(ancho: float = 8.0, alto: float = 5.0):
    fig, ax = plt.subplots(figsize=(ancho, alto))
    ax.set_axis_off()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    return fig, ax


def _caja(ax, x, y, w, h, texto, fc=C_RELLENO, ec=C_SUAVE, fs=10,
          peso="normal", radio=3, color_texto=C_TINTA):
    caja = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.6,rounding_size={radio}",
        linewidth=1.4, facecolor=fc, edgecolor=ec, zorder=2,
    )
    ax.add_patch(caja)
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center",
            fontsize=fs, fontweight=peso, color=color_texto, zorder=3)
    return caja


def _flecha(ax, p1, p2, color=C_ACENTO, lw=2.0, rad=0.0, ls="-"):
    flecha = FancyArrowPatch(
        p1, p2, arrowstyle="-|>", linewidth=lw, color=color,
        connectionstyle=f"arc3,rad={rad}", linestyle=ls,
        mutation_scale=16, zorder=4, shrinkA=2, shrinkB=2,
    )
    ax.add_patch(flecha)
    return flecha


def _rotulo(ax, x, y, texto, color=C_TINTA, fs=9, peso="normal",
            ha="center", va="center", rot=0):
    ax.text(x, y, texto, color=color, fontsize=fs, fontweight=peso,
            ha=ha, va=va, rotation=rot, zorder=5)


# ===========================================================================
# 01 — Que es una celula: niveles de organizacion
# ===========================================================================
def fig_01():
    fig, ax = _lienzo(9.5, 4.0)
    niveles = [
        ("Célula", "unidad que simulamos", C_ACENTO2),
        ("Tejido", "grupo de células", C_ACENTO),
        ("Órgano", "grupo de tejidos", C_ALERTA),
        ("Sistema", "grupo de órganos", C_PELIGRO),
        ("Organismo", "el conjunto", C_SUAVE),
    ]
    w, gap = 17.0, 2.4
    total = len(niveles) * w + (len(niveles) - 1) * gap
    x = (100 - total) / 2
    for i, (nom, sub, col) in enumerate(niveles):
        _caja(ax, x, 42, w, 26, "", fc=col, ec=col)
        ax.text(x + w / 2, 58, nom, ha="center", va="center", fontsize=11,
                fontweight="bold", color="white", zorder=3)
        ax.text(x + w / 2, 49, sub, ha="center", va="center", fontsize=8,
                color="white", zorder=3)
        if i < len(niveles) - 1:
            _flecha(ax, (x + w + 0.2, 55), (x + w + gap - 0.2, 55),
                    color=C_SUAVE, lw=1.8)
        x += w + gap
    _rotulo(ax, 50, 82, "Niveles de organización: nos centramos en la célula",
            fs=13, peso="bold")
    _rotulo(ax, 50, 24, "La Fase 4 introduce tejidos: células que comparten medio",
            fs=9.5, color=C_SUAVE)
    return fig


# ===========================================================================
# 02 — Organulos: la celula como fabrica (subsistemas que simulamos)
# ===========================================================================
def fig_02():
    fig, ax = _lienzo(9, 5.4)
    _rotulo(ax, 50, 95, "La fábrica celular: los 4 subsistemas que simulamos",
            fs=13, peso="bold")

    membrana = FancyBboxPatch((6, 12), 88, 70, boxstyle="round,pad=1,rounding_size=6",
                              linewidth=2.4, facecolor="none", edgecolor=C_ACENTO, zorder=1)
    ax.add_patch(membrana)
    _rotulo(ax, 50, 78, "FRONTERA — membrana (doc 03): entradas y salidas",
            fs=9.5, color=C_ACENTO, peso="bold")

    _caja(ax, 12, 52, 34, 18, "MOTOR\nmitocondrias\nnutriente -> energía (ATP)",
          fc="#FEF3C7", ec=C_ALERTA, fs=9.5, peso="bold")
    _caja(ax, 54, 52, 34, 18, "INVENTARIO\nbiomasa (B)\nmateria para crecer",
          fc="#D1FAE5", ec=C_ACENTO2, fs=9.5, peso="bold")
    _caja(ax, 12, 22, 34, 20, "CENTRAL DE MANDO\nnúcleo + ribosomas\ngenoma = vector θ",
          fc="#DBEAFE", ec=C_ACENTO, fs=9.5, peso="bold")
    _caja(ax, 54, 22, 34, 20, "RESIDUOS\nlisosomas\nqué gestionar (doc 07)",
          fc="#FEE2E2", ec=C_PELIGRO, fs=9.5, peso="bold")

    _flecha(ax, (46, 61), (54, 61), color=C_ALERTA, lw=2.2)
    _rotulo(ax, 50, 65, "E", fs=10, color=C_ALERTA, peso="bold")

    _flecha(ax, (2, 61), (12, 61), color=C_ACENTO2, lw=2.2)
    _rotulo(ax, 2, 66, "nutriente", fs=8.5, color=C_ACENTO2, ha="left")
    _flecha(ax, (88, 32), (98, 32), color=C_PELIGRO, lw=2.2)
    _rotulo(ax, 98, 37, "residuo", fs=8.5, color=C_PELIGRO, ha="right")

    _rotulo(ax, 50, 6, "Lo demás (Golgi, RE, citoesqueleto...) no cambia el presupuesto vital",
            fs=9, color=C_SUAVE)
    return fig


# ===========================================================================
# 03 — Membrana y transporte: flujos por la frontera
# ===========================================================================
def fig_03():
    fig, ax = _lienzo(9, 5.2)
    _rotulo(ax, 50, 95, "Intercambio con el entorno a través de la membrana",
            fs=13, peso="bold")

    _caja(ax, 4, 38, 26, 30, "ENTORNO\nmedio compartido\nS_ext, residuo W",
          fc="#EFF6FF", ec=C_ACENTO, fs=9.5)
    _caja(ax, 70, 38, 26, 30, "CÉLULA\nestado interno\nE, B, θ",
          fc="#ECFDF5", ec=C_ACENTO2, fs=9.5)

    _flecha(ax, (30, 60), (70, 60), color=C_ACENTO2, lw=2.6)
    _rotulo(ax, 50, 66, "absorción  (Monod)", fs=10, color=C_ACENTO2, peso="bold")
    _rotulo(ax, 50, 55, "crece con S_ext y se satura\n-> V_max, K_s  (gasta ATP)",
            fs=8.5, color=C_TINTA)

    _flecha(ax, (70, 45), (30, 45), color=C_PELIGRO, lw=2.2)
    _rotulo(ax, 50, 40, "CO₂ / residuo  (subproducto del metabolismo)",
            fs=9, color=C_PELIGRO)

    _rotulo(ax, 50, 22, "La célula responde al medio:  tasa_absorción = f(concentración_externa)",
            fs=9.5, peso="bold")
    _rotulo(ax, 50, 12, "Intercambio local y unidireccional: lo que una célula hace afecta al medio común",
            fs=8.5, color=C_SUAVE)
    return fig


# ===========================================================================
# 04 — Metabolismo: balance energetico (ingresos vs gastos)
# ===========================================================================
def fig_04():
    fig, ax = _lienzo(9, 5.2)
    _rotulo(ax, 50, 95, "Presupuesto energético de la célula", fs=13, peso="bold")

    _caja(ax, 4, 55, 26, 22, "INGRESO\nnutriente absorbido\nx rendimiento Y",
          fc="#D1FAE5", ec=C_ACENTO2, fs=9.5, peso="bold")
    _caja(ax, 40, 72, 27, 16, "Mantenimiento\nm · B  (basal)",
          fc="#FEE2E2", ec=C_PELIGRO, fs=9)
    _caja(ax, 70, 72, 26, 16, "Transporte\nactivo + construcción",
          fc="#FEE2E2", ec=C_PELIGRO, fs=9)
    _caja(ax, 40, 40, 56, 22,
          "ENERGÍA  E\nlo que sobra -> crecimiento (biomasa)\nlo que falta -> hambre",
          fc="#FEF3C7", ec=C_ALERTA, fs=10, peso="bold")

    _flecha(ax, (30, 66), (40, 60), color=C_ACENTO2, lw=2.4)
    _flecha(ax, (53, 72), (58, 62), color=C_PELIGRO, lw=2.0)
    _flecha(ax, (83, 72), (72, 62), color=C_PELIGRO, lw=2.0)
    _flecha(ax, (68, 40), (68, 30), color=C_ACENTO, lw=2.2)
    _rotulo(ax, 76, 33, "crecer  (B aumenta)", fs=9, color=C_ACENTO)

    _caja(ax, 4, 20, 26, 16, "RESIDUO  W\nCO₂ proporcional\nal metabolismo",
          fc="#FEE2E2", ec=C_PELIGRO, fs=9)
    _flecha(ax, (30, 60), (17, 36), color=C_PELIGRO, lw=1.8, ls="--", rad=0.15)

    _rotulo(ax, 50, 8, "Eficiencia ~30-35%: no todo el nutriente se vuelve biomasa (Y < 1)",
            fs=9, color=C_SUAVE)
    return fig


# ===========================================================================
# 04b — Metabolismo: la ruta de la glucosa (esquema simplificado)
# ===========================================================================
def fig_04b():
    fig, ax = _lienzo(9.5, 5.0)
    _rotulo(ax, 50, 95, "La ruta de la glucosa: de la comida al ATP",
            fs=13, peso="bold")

    _caja(ax, 2, 62, 15, 15, "Glucosa\n(C₆H₁₂O₆)", fc="#D1FAE5", ec=C_ACENTO2,
          fs=10, peso="bold")
    _caja(ax, 26, 62, 13, 15, "Piruvato", fc="#DBEAFE", ec=C_ACENTO, fs=10)
    _caja(ax, 48, 62, 17, 15, "Ciclo de Krebs\nNADH / FADH₂", fc="#DBEAFE",
          ec=C_ACENTO, fs=9.5)
    _caja(ax, 74, 62, 24, 15, "Cadena respiratoria\n≈ 26–28 ATP", fc="#FEF3C7",
          ec=C_ALERTA, fs=9.5, peso="bold")

    _flecha(ax, (17, 69.5), (26, 69.5), color=C_ACENTO2, lw=2.2)
    _rotulo(ax, 21.5, 74.5, "glucólisis", fs=8.5)
    _rotulo(ax, 21.5, 64, "ATP neto: +2", fs=8, color=C_ACENTO2)
    _flecha(ax, (39, 69.5), (48, 69.5), color=C_ACENTO, lw=2.2)
    _rotulo(ax, 43.5, 74.5, "con O₂", fs=8.5)
    _flecha(ax, (65, 69.5), (74, 69.5), color=C_ALERTA, lw=2.2)
    _rotulo(ax, 69.5, 74.5, "electrones", fs=8.5)

    _caja(ax, 3, 20, 25, 17, "Lactato\n(sin O₂: solo 2 ATP,\npero rápido)",
          fc="#FEF3C7", ec=C_ALERTA, fs=8.5)
    _flecha(ax, (10, 62), (10, 37), color=C_SUAVE, lw=1.8, ls="--")
    _rotulo(ax, 14, 49, "sin O₂\n(fermentación)", fs=8.5, color=C_SUAVE, ha="left")

    _rotulo(ax, 52, 50, "Balance aerobio: ≈ 30–32 ATP por glucosa",
            fs=10.5, peso="bold", color=C_ACENTO2)

    _caja(ax, 62, 20, 36, 15, "Residuos:  CO₂ + H₂O", fc="#FEE2E2",
          ec=C_PELIGRO, fs=10, peso="bold")
    _flecha(ax, (86, 62), (86, 35), color=C_PELIGRO, lw=1.8)

    _rotulo(ax, 50, 7, "Nosotros asumiremos siempre metabolismo aerobio: todo se resume "
                       "al presupuesto energético del modelo", fs=9, color=C_SUAVE)
    return fig


# ===========================================================================
# 05 — ADN, genes y proteinas: el dogma central y theta
# ===========================================================================
def fig_05():
    fig, ax = _lienzo(9, 4.6)
    _rotulo(ax, 50, 93, "Del ADN a la función: el dogma central (y su análogo en el modelo)",
            fs=12.5, peso="bold")

    _caja(ax, 5, 55, 24, 20, "ADN\ninstrucciones\n(doble hélice)",
          fc="#DBEAFE", ec=C_ACENTO, fs=9.5, peso="bold")
    _caja(ax, 38, 55, 24, 20, "ARN\ncopia que sale\na trabajar",
          fc="#E0E7FF", ec=C_ACENTO, fs=9.5)
    _caja(ax, 71, 55, 24, 20, "PROTEÍNA\nhace el trabajo\n(enzimas, estructura)",
          fc="#D1FAE5", ec=C_ACENTO2, fs=9.5, peso="bold")
    _flecha(ax, (29, 65), (38, 65), color=C_ACENTO, lw=2.2)
    _rotulo(ax, 33.5, 69, "transcripción", fs=8, color=C_ACENTO)
    _flecha(ax, (62, 65), (71, 65), color=C_ACENTO2, lw=2.2)
    _rotulo(ax, 66.5, 69, "traducción", fs=8, color=C_ACENTO2)

    _caja(ax, 20, 18, 60, 22,
          "EN EL MODELO (T2):  no simulamos bases ni proteínas.\n"
          "Cada célula lleva un vector de parámetros  θ = (θ₁, …, θₙ)\n"
          "que hace de genotipo: se hereda y muta en la división.",
          fc="#FEF3C7", ec=C_ALERTA, fs=9.5)
    _flecha(ax, (50, 55), (50, 40), color=C_SUAVE, lw=2.0, ls="--")
    _rotulo(ax, 50, 47, "simplificación", fs=8.5, color=C_SUAVE)
    return fig


# ===========================================================================
# 06 — Ciclo celular: el anillo de fases
# ===========================================================================
def fig_06():
    fig, ax = plt.subplots(figsize=(6.4, 6.0))
    ax.set_axis_off()
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.4, 1.35)
    ax.set_aspect("equal")

    r_ext, r_int = 1.0, 0.62
    fases = [
        ("G1\ncrece", 90, 200, C_ACENTO2),
        ("S\ncopia ADN", 200, 280, C_ACENTO),
        ("G2\nprepara", 280, 330, C_ALERTA),
        ("M\ndivide", 330, 450, C_PELIGRO),
    ]
    for nom, a0, a1, col in fases:
        ax.add_patch(Wedge((0, 0), r_ext, a0, a1, width=r_ext - r_int,
                           facecolor=col, edgecolor="white", linewidth=2, alpha=0.92))
        amed = np.deg2rad((a0 + a1) / 2)
        rm = (r_ext + r_int) / 2
        ax.text(rm * np.cos(amed), rm * np.sin(amed), nom, ha="center", va="center",
                fontsize=10, fontweight="bold", color="white")

    for a in (60, 170, 250, 320, 410):
        ar = np.deg2rad(a)
        x0, y0 = (r_ext + 0.1) * np.cos(ar), (r_ext + 0.1) * np.sin(ar)
        x1, y1 = (r_ext + 0.1) * np.cos(ar + 0.18), (r_ext + 0.1) * np.sin(ar + 0.18)
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=C_TINTA, lw=1.6))

    ax.text(0, 0.08, "ciclo", ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(0, -0.10, "celular", ha="center", va="center", fontsize=13, fontweight="bold")
    ax.text(0, -0.30, "INTERFASE = G1+S+G2", ha="center", va="center",
            fontsize=8.5, color=C_SUAVE)

    ax.set_title("El ciclo celular y la división", fontsize=13, fontweight="bold", pad=14)
    fig.text(0.5, 0.04,
             "En el simulador: la división es condicional (E ≥ umbral) y reparte biomasa/energía entre 2 hijas",
             ha="center", fontsize=8.5, color=C_SUAVE)
    return fig


# ===========================================================================
# 07 — Homeostasis y muerte: los dos interruptores
# ===========================================================================
def fig_07():
    fig, ax = _lienzo(9, 5.0)
    _rotulo(ax, 50, 94, "Regular el estado interno y decidir cuándo morir",
            fs=13, peso="bold")

    _caja(ax, 8, 62, 84, 20,
          "HOMEOSTASIS — umbrales y realimentación\n"
          "poca energía -> prioridad a mantenimiento sobre crecimiento   |   "
          "mucho residuo -> se frena el metabolismo",
          fc="#EFF6FF", ec=C_ACENTO, fs=9.5)

    _caja(ax, 8, 30, 40, 24, "APOPTOSIS\nmuerte programada, limpia\nla biomasa se RECICLA al medio",
          fc="#D1FAE5", ec=C_ACENTO2, fs=9.5, peso="bold")
    _caja(ax, 52, 30, 40, 24, "NECROSIS\nmuerte traumática, sucia\nla biomasa se vuelve RESIDUO tóxico",
          fc="#FEE2E2", ec=C_PELIGRO, fs=9.5, peso="bold")

    _rotulo(ax, 28, 24, "E < E_min sostenida", fs=9, peso="bold")
    _rotulo(ax, 72, 24, "W ≥ W_toxic  /  daño agudo", fs=9, peso="bold")
    _flecha(ax, (28, 30), (28, 26), color=C_ACENTO2, lw=1.8)
    _flecha(ax, (72, 30), (72, 26), color=C_PELIGRO, lw=1.8)

    _rotulo(ax, 50, 12, "La necrosis crea realimentación negativa: más muerte -> más residuo -> más muerte (ciclos de colapso, Fase 2)",
            fs=8.5, color=C_SUAVE)
    return fig


# ===========================================================================
# 08 — Mutacion y variacion: distribucion gaussiana y trade-off de pm
# ===========================================================================
def fig_08():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.4))
    fig.suptitle("La mutación como perturbación gaussiana   θ' = θ + ε",
                 fontsize=13, fontweight="bold")

    ax = axes[0]
    sigma = 1.0
    x = np.linspace(-4, 4, 400)
    y = (1 / (sigma * np.sqrt(2 * np.pi))) * np.exp(-0.5 * (x / sigma) ** 2)
    ax.plot(x, y, color=C_ACENTO, lw=2.2)
    ax.fill_between(x, y, color=C_ACENTO, alpha=0.15)
    ax.axvline(0, color=C_SUAVE, lw=1, ls="--")
    ax.annotate("", xy=(sigma, 0.06), xytext=(0, 0.06),
                arrowprops=dict(arrowstyle="<->", color=C_TINTA, lw=1.4))
    ax.text(sigma / 2, 0.10, "σ", ha="center", fontsize=11)
    ax.set_title("ε ~ N(0, σ²)", fontsize=11)
    ax.set_xlabel("perturbación  ε")
    ax.set_ylabel("densidad")
    ax.set_ylim(0, 0.45)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    ax = axes[1]
    rng = np.random.default_rng(7)
    pm = np.array([1e-4, 1e-3, 1e-2, 5e-2, 2e-1])
    fitness = 1.0 / (1.0 + 6.0 * pm) + rng.normal(0, 0.01, pm.size)
    ax.plot(pm, fitness, "o-", color=C_PELIGRO, lw=2.2)
    ax.set_xscale("log")
    ax.set_title("Trade-off: tasa de mutación  p_m", fontsize=11)
    ax.set_xlabel("p_m  (escala log)")
    ax.set_ylabel("calidad media de las hijas")
    ax.set_xlim(5e-5, 5e-1)
    ax.set_ylim(0, 1.1)
    ax.text(2e-4, 0.95, "muy baja:\napenas variación", fontsize=8, color=C_SUAVE, ha="left")
    ax.text(1.6e-1, 0.30, "muy alta:\ncarga mutacional", fontsize=8, color=C_SUAVE, ha="right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    fig.text(0.5, 0.02,
             "La mutación es aleatoria respecto a la necesidad; la adaptación surge después, por selección diferencial (Fase 3)",
             ha="center", fontsize=8.5, color=C_SUAVE)
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))
    return fig


# ===========================================================================
# 09 — La celula generica: diagrama de estados
# ===========================================================================
def fig_09():
    fig, ax = _lienzo(9, 5.6)
    _rotulo(ax, 50, 96, "Estados de la célula genérica y sus transiciones",
            fs=13, peso="bold")

    _caja(ax, 6, 62, 26, 16, "CRECE\nacumula E y B", fc="#D1FAE5", ec=C_ACENTO2,
          fs=10, peso="bold")
    _caja(ax, 40, 62, 24, 16, "SE DIVIDE\nE ≥ E_div, B ≥ B_min", fc="#DBEAFE",
          ec=C_ACENTO, fs=9.5, peso="bold")
    _caja(ax, 70, 62, 24, 16, "2 HIJAS\nθ heredado ± mutación", fc="#E0E7FF",
          ec=C_ACENTO, fs=9)
    _caja(ax, 6, 28, 26, 16, "HAMBRE\ningreso < mantenimiento", fc="#FEF3C7",
          ec=C_ALERTA, fs=9.5, peso="bold")
    _caja(ax, 40, 28, 54, 16, "MUERE\napoptosis (recicla) / necrosis (contamina)",
          fc="#FEE2E2", ec=C_PELIGRO, fs=9.5, peso="bold")

    # Flujo principal de vida
    _flecha(ax, (32, 70), (40, 70), color=C_ACENTO2, lw=2.2)
    _flecha(ax, (64, 70), (70, 70), color=C_ACENTO, lw=2.2)

    # Las hijas vuelven a CRECE (circuito por debajo, sin pisar la flecha de hambre)
    _flecha(ax, (82, 62), (82, 54), color=C_SUAVE, lw=1.8, ls="--")
    _flecha(ax, (82, 54), (25, 54), color=C_SUAVE, lw=1.8, ls="--")
    _flecha(ax, (25, 54), (25, 62), color=C_SUAVE, lw=1.8, ls="--")
    _rotulo(ax, 53, 56.5, "las hijas vuelven a CRECE", fs=8.5, color=C_SUAVE)

    # Caida a hambre y muerte
    _flecha(ax, (13, 62), (13, 44), color=C_ALERTA, lw=2.2)
    _rotulo(ax, 15.5, 53, "E < E_min\nsostenida", fs=8.5, color=C_ALERTA, ha="left")
    _flecha(ax, (32, 36), (40, 36), color=C_PELIGRO, lw=2.2)

    # Estres por residuo: empuja hacia la muerte
    _flecha(ax, (67, 23.5), (67, 27.5), color=C_PELIGRO, lw=1.8, ls="--")
    _rotulo(ax, 67, 20, "Estrés:  W ≥ W_toxic frena el metabolismo y empuja hacia la muerte",
            fs=8.5, color=C_PELIGRO)

    _rotulo(ax, 50, 8, "Flujo central:  CRECE -> SE DIVIDE -> (hijas) CRECE;  la caida a HAMBRE/MUERE la provoca el presupuesto energetico",
            fs=8.5, color=C_SUAVE)
    return fig


# ===========================================================================
# M0 — Ciclo de modelizacion
# ===========================================================================
def fig_modelizacion_ciclo():
    fig, ax = _lienzo(9, 4.4)
    _rotulo(ax, 50, 93, "El ciclo de modelización (se repite por fase)",
            fs=13, peso="bold")
    pasos = [
        ("Observación\nbiológica", C_ACENTO2),
        ("Hipótesis\nmatemática", C_ACENTO),
        ("Simulación\n(Euler/RK4)", C_ALERTA),
        ("Comparación\ncon datos", C_PELIGRO),
        ("Ajuste /\nrechazo", C_SUAVE),
    ]
    w, gap = 16.5, 2.6
    total = len(pasos) * w + (len(pasos) - 1) * gap
    x = (100 - total) / 2
    for i, (nom, col) in enumerate(pasos):
        _caja(ax, x, 44, w, 24, nom, fc=col, ec=col, fs=9, peso="bold",
              color_texto="white")
        if i < len(pasos) - 1:
            _flecha(ax, (x + w + 0.3, 56), (x + w + gap - 0.3, 56),
                    color=C_SUAVE, lw=1.8)
        x += w + gap
    _flecha(ax, (x - gap, 44), (6, 32), color=C_SUAVE, lw=1.6, ls="--", rad=-0.25)
    _rotulo(ax, 50, 24, "No se avanza de fase sin cerrar el anterior",
            fs=9.5, peso="bold")
    return fig


# ===========================================================================
# M1 — Cinetica de Monod
# ===========================================================================
def fig_monod():
    fig, ax = plt.subplots(figsize=(6.6, 4.6))
    S = np.linspace(0, 12, 500)
    mu_max, K_s = 1.0, 2.0
    mu = mu_max * S / (K_s + S)

    ax.plot(S, mu, color=C_ACENTO, lw=2.6,
            label=r"$\mu(S)=\mu_{max}\,\frac{S}{K_s+S}$")
    ax.axhline(mu_max, color=C_SUAVE, lw=1.2, ls="--")
    ax.axvline(K_s, color=C_SUAVE, lw=1.2, ls="--")
    ax.plot([K_s], [mu_max / 2], "o", color=C_PELIGRO, zorder=5)

    ax.annotate(r"$\mu_{max}$ (saturación)", xy=(9, mu_max), xytext=(6.2, mu_max * 1.04),
                fontsize=9.5, color=C_SUAVE)
    ax.annotate(r"$K_s$:  S con $\mu=\mu_{max}/2$", xy=(K_s, mu_max / 2),
                xytext=(0.5, 0.88), fontsize=9.5, color=C_PELIGRO, ha="left",
                arrowprops=dict(arrowstyle="->", color=C_PELIGRO, lw=1.3))

    ax.set_xlabel("concentración de recurso  S")
    ax.set_ylabel("tasa  $\\mu(S)$")
    ax.set_title("Cinética de Monod: crece y se satura", fontsize=12.5, fontweight="bold")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.15)
    ax.grid(True, alpha=0.25)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="lower right", frameon=False, fontsize=10)
    fig.text(0.5, 0.02,
             "Lineal en S pequeña, saturada en μ_max, medida experimentalmente desde 1949",
             ha="center", fontsize=8.5, color=C_SUAVE)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


# ===========================================================================
# Registro y ejecucion
# ===========================================================================
DIAGRAMAS = {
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
    "M0": ("M00-ciclo-modelizacion", fig_modelizacion_ciclo),
    "M1": ("M00-cinetica-monod", fig_monod),
}


def main() -> int:
    p = argparse.ArgumentParser(description="Genera los diagramas de teoria/.")
    p.add_argument("--salida", default=None, help="Carpeta de destino (def: teoria/imagenes)")
    p.add_argument("--solo", nargs="*", default=None, help="Claves a generar (p. ej. 01 03 M1)")
    p.add_argument("--formato", default="png", choices=["png", "svg", "pdf"])
    a = p.parse_args()

    destino = Path(a.salida) if a.salida else RAIZ / "teoria" / "imagenes"
    destino.mkdir(parents=True, exist_ok=True)

    claves = a.solo or list(DIAGRAMAS)
    generados = 0
    for clave in claves:
        if clave not in DIAGRAMAS:
            print(f"[aviso] clave desconocida: {clave}", file=sys.stderr)
            continue
        nombre, func = DIAGRAMAS[clave]
        fig = func()
        ruta = destino / f"{nombre}.{a.formato}"
        fig.savefig(ruta, dpi=200, bbox_inches="tight")
        plt.close(fig)
        print(f"[ok] {ruta.relative_to(RAIZ)}")
        generados += 1

    print(f"\n{generados} diagrama(s) generados en {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())