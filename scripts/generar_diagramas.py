#!/usr/bin/env python3
"""Genera los diagramas (PNG) que ilustran la documentacion de teoria/.

Un diagrama por documento, mas dos extras para el documento de modelizacion
(el ciclo de modelizacion y la cinetica de Monod). Todos se dibujan con
matplotlib, en color y con una paleta comun, de modo que son reproducibles y
editables (no dependen de recursos externos ni de licencias de terceros).

Uso:
    python scripts/generar_diagramas.py            # genera todos los PNG
    python scripts/generar_diagramas.py --salida otra_carpeta
    python scripts/generar_diagramas.py --solo 03  # solo claves (01-09, 04B, M0, M1, M01-M04)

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
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, Patch, Wedge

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

    membrana = FancyBboxPatch((2, 10), 96, 76, boxstyle="round,pad=1,rounding_size=6",
                              linewidth=2.4, facecolor="none", edgecolor=C_ACENTO, zorder=1)
    ax.add_patch(membrana)
    _rotulo(ax, 50, 81.5, "FRONTERA — membrana (doc 03): entradas y salidas",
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

    _flecha(ax, (3.8, 61), (12, 61), color=C_ACENTO2, lw=2.2)
    _rotulo(ax, 3.8, 65.8, "nutriente", fs=8.5, color=C_ACENTO2, ha="left")
    _flecha(ax, (88, 32), (96.2, 32), color=C_PELIGRO, lw=2.2)
    _rotulo(ax, 96.2, 36.8, "residuo", fs=8.5, color=C_PELIGRO, ha="right")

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

    _caja(ax, 1.5, 38, 22, 30, "ENTORNO\nmedio compartido\nS_ext, residuo W",
          fc="#EFF6FF", ec=C_ACENTO, fs=9.5)
    _caja(ax, 76.5, 38, 22, 30, "CÉLULA\nestado interno\nE, B, θ",
          fc="#ECFDF5", ec=C_ACENTO2, fs=9.5)

    _flecha(ax, (24.5, 60), (75.5, 60), color=C_ACENTO2, lw=2.6)
    _rotulo(ax, 50, 66, "absorción  (Monod)", fs=10, color=C_ACENTO2, peso="bold")
    _rotulo(ax, 50, 55, "crece con S_ext y se satura\n-> V_max, K_s  (gasta ATP)",
            fs=8.5, color=C_TINTA)

    _flecha(ax, (75.5, 45), (24.5, 45), color=C_PELIGRO, lw=2.2)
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
    _rotulo(ax, 68, 26.5, "crecer  (B aumenta)", fs=9, color=C_ACENTO)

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

    _caja(ax, 2, 62, 13.5, 15, "Glucosa\n(C₆H₁₂O₆)", fc="#D1FAE5", ec=C_ACENTO2,
          fs=10, peso="bold")
    _caja(ax, 27.5, 62, 11.5, 15, "Piruvato", fc="#DBEAFE", ec=C_ACENTO, fs=10)
    _caja(ax, 48, 62, 17, 15, "Ciclo de Krebs\nNADH / FADH₂", fc="#DBEAFE",
          ec=C_ACENTO, fs=9.5)
    _caja(ax, 74, 62, 24, 15, "Cadena respiratoria\n≈ 26–28 ATP", fc="#FEF3C7",
          ec=C_ALERTA, fs=9.5, peso="bold")

    _flecha(ax, (17, 69.5), (26, 69.5), color=C_ACENTO2, lw=2.2)
    _rotulo(ax, 21.5, 74.5, "glucólisis", fs=8.5)
    _rotulo(ax, 21.5, 65, "ATP neto: +2", fs=7.5, color=C_ACENTO2)
    _flecha(ax, (39.5, 69.5), (47.5, 69.5), color=C_ACENTO, lw=2.2)
    _rotulo(ax, 43.5, 74, "con O₂", fs=8.5)
    _flecha(ax, (65.5, 69.5), (73.5, 69.5), color=C_ALERTA, lw=2.2)
    _rotulo(ax, 69.5, 74, "electrones", fs=8.5)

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
    _rotulo(ax, 33.5, 79.5, "transcripción", fs=8, color=C_ACENTO)
    _flecha(ax, (62, 65), (71, 65), color=C_ACENTO2, lw=2.2)
    _rotulo(ax, 66.5, 79.5, "traducción", fs=8, color=C_ACENTO2)

    _caja(ax, 20, 18, 60, 22,
          "EN EL MODELO (T2):  no simulamos bases ni proteínas.\n"
          "Cada célula lleva un vector de parámetros  θ = (θ₁, …, θₙ)\n"
          "que hace de genotipo: se hereda y muta en la división.",
          fc="#FEF3C7", ec=C_ALERTA, fs=9.5)
    _flecha(ax, (50, 55), (50, 40), color=C_SUAVE, lw=2.0, ls="--")
    _rotulo(ax, 52.5, 47.5, "simplificación", fs=8.5, color=C_SUAVE, ha="left")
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
        rm = (r_ext + r_int) / 2 + 0.04  # sesgo radial: equilibra etiquetas de 1 vs 2 lineas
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
          "poca energía -> prioridad a mantenimiento sobre crecimiento\n"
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
    ax.text(5.5e-5, 0.80, "muy baja:\napenas variación", fontsize=8, color=C_SUAVE, ha="left")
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
# M01 — Sistema de EDO: variables de estado y tasas (Fase 1)
# ===========================================================================
def fig_m01():
    fig, ax = _lienzo(9.5, 6.2)
    _rotulo(ax, 50, 96, "Sistema de EDO — una célula (Fase 1)", fs=13, peso="bold")

    # Entorno -> recurso
    _caja(ax, 4, 56, 20, 14, "MEDIO\nrecurso  S", fc="#D1FAE5", ec=C_ACENTO2,
          fs=9.5, peso="bold")
    # Variables de estado
    _caja(ax, 40, 56, 20, 14, "Energía  E", fc="#FEF3C7", ec=C_ALERTA,
          fs=10.5, peso="bold")
    _caja(ax, 76, 56, 20, 14, "Residuo  W", fc="#FEE2E2", ec=C_PELIGRO,
          fs=10.5, peso="bold")

    # dE/dt = Y·μ(S)·E − m·E   (asimilación)
    _flecha(ax, (24, 66), (40, 66), color=C_ACENTO2, lw=2.4)
    _rotulo(ax, 32, 72, "asimilación\nY·μ(S)·E", fs=9, color=C_ACENTO2, peso="bold")

    # Mantenimiento: pérdida de E
    _flecha(ax, (46, 56), (46, 44), color=C_PELIGRO, lw=2.2)
    _rotulo(ax, 44, 50, "mantenimiento\nm·E", fs=9, color=C_PELIGRO, ha="right")

    # Consumo de recurso hacia fuera (del medio)
    _flecha(ax, (14, 56), (14, 48), color=C_SUAVE, lw=2.0, ls="--")
    _rotulo(ax, 14, 43.5, "consumo\n(1/Y)·μ(S)·E", fs=9, color=C_SUAVE)

    # Producción de residuo: de E hacia W
    _flecha(ax, (60, 61), (76, 61), color=C_PELIGRO, lw=2.0, ls="--", rad=0.18)
    _rotulo(ax, 67, 53, "producción de residuo\n(Yw/Y)·μ(S)·E", fs=9, color=C_PELIGRO)

    # Eliminación: pérdida de W
    _flecha(ax, (90, 56), (90, 44), color=C_SUAVE, lw=2.2)
    _rotulo(ax, 87.5, 49, "eliminación\nδ·W", fs=9, color=C_SUAVE, ha="right")

    # Condiciones: muerte y división
    _rotulo(ax, 27, 24, "muerte si  E < E_min", fs=9.5, color=C_PELIGRO, peso="bold")
    _rotulo(ax, 50, 24, "muerte si  W > W_toxic", fs=9.5, color=C_PELIGRO, peso="bold")
    _rotulo(ax, 74, 24, "se divide si  E > E_div", fs=9.5, color=C_ACENTO, peso="bold")
    _caja(ax, 4, 4, 92, 14,
          "Estados (E, S, W):   dE/dt = Y·μ(S)·E − m·E        "
          "dS/dt = (asimilación) − consumo        dW/dt = producción − δ·W",
          fc="#EFF6FF", ec=C_ACENTO, fs=8.5)
    return fig


# ===========================================================================
# M02 — Población en quimiosostat (Fase 2)
# ===========================================================================
def fig_m02():
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    ax.set_axis_off()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    _rotulo(ax, 50, 96, "Población en quimiosostat (Fase 2)", fs=13, peso="bold")

    # --- reactor ---
    reactor = FancyBboxPatch((30, 32), 40, 46, boxstyle="round,pad=0.8,rounding_size=4",
                             linewidth=2.4, facecolor="#EFF6FF", edgecolor=C_ACENTO,
                             alpha=0.55, zorder=1)
    ax.add_patch(reactor)
    _rotulo(ax, 50, 74, "reactor", fs=9.5, color=C_ACENTO, peso="bold")

    # entrada y salida de medio
    _flecha(ax, (3, 70), (30, 70), color=C_ACENTO2, lw=2.4)
    _rotulo(ax, 16, 76, "S_in\nrecurso fresco", fs=9, color=C_ACENTO2, ha="center")
    _flecha(ax, (70, 70), (97, 70), color=C_ACENTO, lw=2.4)
    _rotulo(ax, 84, 76, "salida\nD·(S_in−S)", fs=9, color=C_ACENTO, ha="center")

    # población y residuo dentro
    _caja(ax, 34, 46, 32, 16, "POBLACIÓN  N\nS: D·(S_in−S) entra\nW se acumula",
          fc="#D1FAE5", ec=C_ACENTO2, fs=8.5, peso="bold")
    _flecha(ax, (50, 46), (50, 38), color=C_PELIGRO, lw=2.0)
    _rotulo(ax, 47, 42, "residuo  W", fs=9, color=C_PELIGRO, ha="right")

    # ecuaciones clave
    _caja(ax, 2, 8, 64, 16,
          "dN/dt = μ(S)(1 − N/K_car)N − μ_death(W)·N\n"
          "dS/dt = D(S_in − S) − (1/Y)·μ(S)·N",
          fc="#FEF3C7", ec=C_ALERTA, fs=9.5, peso="bold")
    _rotulo(ax, 34, 3.5, "D = tasa de dilución\nK_car = capacidad de carga",
            fs=8.5, color=C_SUAVE)

    # --- inset: parábola logística dN/dt vs N (esquina libre bajo la salida) ---
    axi = ax.inset_axes([0.715, 0.27, 0.27, 0.29])
    N = np.linspace(0, 1.0, 400)
    K_car = 1.0
    axi.plot(N, N * (1 - N / K_car), color=C_ACENTO, lw=2.2)
    axi.axhline(0, color=C_SUAVE, lw=1.0)
    axi.plot([0], [0], "o", ms=5, color=C_PELIGRO, zorder=5)
    axi.plot([K_car], [0], "o", ms=6, color=C_ACENTO2, zorder=5,
             markeredgecolor="white", markeredgewidth=1.2)
    axi.text(0.0, -0.05, "N = 0 inestable", ha="left", va="top",
             fontsize=7, color=C_PELIGRO)
    axi.text(1.34, -0.05, "N = K_car estable", ha="right", va="top",
             fontsize=7, color=C_ACENTO2)
    axi.set_xticks([])
    axi.set_yticks([])
    axi.set_xlim(-0.25, 1.35)
    axi.set_ylim(-0.12, 0.42)
    for s in ("top", "right"):
        axi.spines[s].set_visible(False)
    axi.set_title("dN/dt vs N  ·  equilibrios", fontsize=9)

    return fig


# ===========================================================================
# M03 — División y mutación: descendencia y trade-off (Fase 3)
# ===========================================================================
def fig_m03():
    fig, ax = plt.subplots(figsize=(9.0, 6.6))
    ax.set_axis_off()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal", adjustable="box")
    _rotulo(ax, 50, 96, "División y mutación (Fase 3)", fs=13, peso="bold")

    def _cel(x, y, r, col, fc, texto):
        ax.add_patch(Circle((x, y), r, linewidth=1.6, facecolor=fc,
                            edgecolor=col, zorder=3))
        ax.text(x, y, texto, ha="center", va="center", fontsize=8.5,
                color=C_TINTA, zorder=4)

    # división madre -> hijas
    _cel(50, 72, 9, C_ACENTO, "#DBEAFE", "madre\nθ")
    _flecha(ax, (42, 65), (20, 46), color=C_SUAVE, lw=1.8, ls="--")
    _flecha(ax, (58, 65), (80, 46), color=C_SUAVE, lw=1.8, ls="--")
    _rotulo(ax, 50, 60, "se divide en 2 hijas", fs=8.5, color=C_SUAVE)
    _cel(14, 38, 7, C_ACENTO2, "#D1FAE5", "θ'")
    _cel(86, 38, 7, C_ACENTO2, "#D1FAE5", "θ'")

    # campana gaussiana junto a una divisão (esquina superior izquierda libre)
    axg = ax.inset_axes([0.02, 0.55, 0.20, 0.28])
    xg = np.linspace(-4, 4, 400)
    axg.plot(xg, np.exp(-0.5 * xg ** 2), color=C_ACENTO, lw=2.0)
    axg.fill_between(xg, np.exp(-0.5 * xg ** 2), color=C_ACENTO, alpha=0.15)
    axg.axvline(0, color=C_SUAVE, lw=1, ls="--")
    axg.set_xticks([])
    axg.set_yticks([])
    axg.set_title("p_m: mutación", fontsize=9)
    for s in ("top", "right"):
        axg.spines[s].set_visible(False)
    _rotulo(ax, 33, 51, "θ' = θ + ε\nε ~ N(0, σ²)\ncon prob. p_m", fs=9,
            color=C_ACENTO, ha="left")

    # derivado genético / drift en 3-4 generaciones: eje de μ_max
    _rotulo(ax, 50, 26, "derivado genético (drift) de un parámetro  μ_max",
            fs=9.5, peso="bold")
    rng = np.random.default_rng(3)
    xs = np.array([30, 38, 47, 56])
    ys = np.array([16, 19, 15, 18]) + rng.normal(0, 0.4, 4)
    for i in range(3):
        _flecha(ax, (xs[i], ys[i]), (xs[i + 1], ys[i + 1]), color=C_ACENTO, lw=1.6)
    for xi, yi in zip(xs, ys):
        ax.add_patch(Circle((xi, yi), 1.6, facecolor=C_ACENTO, edgecolor=C_TINTA,
                            linewidth=0.8, zorder=4))
    _rotulo(ax, 24, 9, "generación 1", fs=8, color=C_SUAVE)
    _rotulo(ax, 53, 9, "generación 4", fs=8, color=C_SUAVE)

    # trade-off
    _caja(ax, 66, 4, 32, 16,
          "recurso abundante ->\ngana la rápida (μ_max alto)\nrecurso escaso -> gana la\n"
          "eficiente (K_s bajo)",
          fc="#EFF6FF", ec=C_ACENTO, fs=8.5)
    return fig


# ===========================================================================
# M04 — Espacio, difusión y tipos celulares (Fase 4)
# ===========================================================================
def fig_m04():
    fig, ax = plt.subplots(figsize=(9.0, 6.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal", adjustable="box")

    # rejilla 2D (parrilla cuadrada 50x50 en coords 0-100)
    for gx in range(0, 101, 10):
        ax.plot([gx, gx], [25, 75], color=C_SUAVE, lw=0.5, alpha=0.35, zorder=1)
    for gy in range(25, 76, 10):
        ax.plot([0, 100], [gy, gy], color=C_SUAVE, lw=0.5, alpha=0.35, zorder=1)
    ax.add_patch(plt.Rectangle((0, 25), 100, 50, fill=False, edgecolor=C_SUAVE,
                               linewidth=1.4, zorder=2))

    # gradiente de recurso que decae desde un foco (centro 60,60 → celdas en y 50/38)
    n = 60
    gx = np.linspace(0, 100, n)
    gy = np.linspace(25, 75, n)
    X, Y = np.meshgrid(gx, gy)
    fx, fy = 60.0, 60.0
    field = np.exp(-(((X - fx) ** 2 + (Y - fy) ** 2) / (2 * 22.0 ** 2)))
    grad = ax.imshow(field, extent=[0, 100, 25, 75], origin="lower",
                     cmap="Greens", alpha=0.55, zorder=0, aspect="auto")
    ax.set_aspect("equal", adjustable="box")  # imshow resetea el aspect a "auto"
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_yticks([20, 40, 60])
    ax.tick_params(labelsize=8, colors=C_SUAVE, length=3)
    for s in ax.spines.values():
        s.set_color(C_SUAVE)
        s.set_linewidth(0.8)
    ax.text(fx, fy + 6.5, "foco de\nrecurso S", ha="center", va="bottom",
            fontsize=8.5, color=C_ACENTO2, fontweight="bold", zorder=5)

    # células (radios distintos, colores por perfil)
    celulas = [
        (24, 58, 8.0, C_ACENTO, "BDM", "genérica"),
        (42, 44, 6.5, C_ACENTO2, "BME", "epitelial"),
        (64, 38, 7.5, C_ALERTA, "BDM", "muscular"),
        (84, 56, 5.5, C_PELIGRO, "BDG", "glándula"),
    ]
    for cx, cy, r, ecol, tag, nombre in celulas:
        ax.add_patch(Circle((cx, cy), r, linewidth=1.8, facecolor="white",
                            edgecolor=ecol, zorder=4))
        ax.text(cx, cy, tag, ha="center", va="center", fontsize=8,
                fontweight="bold", color=ecol, zorder=5)

    # difusión: el recurso entra hacia las células, el residuo sale de ellas
    flechas_in = [((40, 64), (32, 61)),     # -> genérica
                  ((56, 50), (48, 47)),     # -> epitelial
                  ((74, 42), (71, 40.5)),   # -> muscular
                  ((72, 58), (78.5, 57))]   # -> glándula
    flechas_out = [((17.5, 54), (12.5, 47)),   # genérica -> residuo
                   ((37, 38), (32, 31)),        # epitelial -> residuo
                   ((61, 30), (54, 27)),        # muscular -> residuo
                   ((89, 52), (93, 45))]        # glándula -> residuo
    for (x0, y0), (x1, y1) in flechas_in:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", color=C_ACENTO, lw=1.3,
                                    alpha=0.85), zorder=4)
    for (x0, y0), (x1, y1) in flechas_out:
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", color=C_PELIGRO, lw=1.3,
                                    alpha=0.85, ls="--"), zorder=4)

    _rotulo(ax, 50, 97, "Espacio, difusión y tipos celulares (Fase 4)",
            fs=13, peso="bold")

    # leyenda de perfiles y flujos (bajo la rejilla, esquina libre)
    perfiles = [
        (C_ACENTO, "genérica (μ_max, K_s medios)"),
        (C_ACENTO2, "epitelial (K_s bajo)"),
        (C_ALERTA, "muscular (μ_max alto)"),
        (C_PELIGRO, "glándula (produce residuo)"),
        (C_ACENTO, None),
        (C_PELIGRO, None),
    ]
    handles = []
    for col, texto in perfiles:
        if texto:
            handles.append(Patch(facecolor="white", edgecolor=col, lw=1.6,
                                 label=texto))
        elif col == C_ACENTO:
            handles.append(Line2D([0], [0], color=C_ACENTO, lw=1.3,
                                  label="recurso difunde hacia células"))
        else:
            handles.append(Line2D([0], [0], color=C_PELIGRO, lw=1.3, ls="--",
                                  label="residuo difunde hacia fuera"))
    lg = ax.legend(handles=handles, loc="upper left", fontsize=7.5, frameon=True,
                   facecolor="white", edgecolor=C_SUAVE, framealpha=0.95,
                   bbox_to_anchor=(-0.005, 0.225), title="perfiles celulares",
                   title_fontsize=8)
    lg.get_frame().set_linewidth(0.8)
    cb = fig.colorbar(grad, ax=ax, fraction=0.04, pad=0.02,
                      ticks=[0.0, 0.25, 0.5, 0.75, 1.0])
    cb.ax.set_ylim(-0.03, 1.06)  # margen: que no se recorten las marcas 0.00 y 1.00
    cb.set_label("recurso S", fontsize=9)
    cb.ax.tick_params(labelsize=8)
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
    "M01": ("M01-sistema-ode", fig_m01),
    "M02": ("M02-quimiosostat", fig_m02),
    "M03": ("M03-mutacion-lineaje", fig_m03),
    "M04": ("M04-espacio-difusion", fig_m04),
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