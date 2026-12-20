> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Journal — Simulador de procesos celulares

> Propósito: registrar el contexto, las decisiones y el estado del proyecto para retomar el trabajo en cualquier chat nuevo. Leer este archivo primero. Las decisiones sustituidas se borran y se reemplazan por las nuevas.

**Última actualización:** 2026-12-20

---

## Proyecto

Software para simular procesos celulares: cómo se alimentan, qué residuos dejan, cómo se reproducen y con qué probabilidad mutan. Punto de partida: una **célula genérica** cuya única función es "vivir"; más adelante se especializará para distintos tipos celulares del cuerpo.

Perfil del usuario: sin formación en biología ni medicina → cada fase debe incluir la base teórica correspondiente con lecturas enlazadas.

## Decisiones tomadas (vigentes)

| # | Decisión | Motivo |
|---|---|---|
| D1 | Abordaje **de lo simple a lo complejo**, en 5 fases (0–4), validando cada fase antes de avanzar | Evita modelos gigantes ininterpretables (arXiv:2608.06998) |
| D2 | Fase 1 = modelo EDO de **una sola célula** (energía E, recurso S, residuo W) con cinética de Monod | Núcleo mínimo viable antes de poblaciones |
| D3 | Mutación = perturbación gaussiana $\theta' = \theta + \varepsilon$, $\varepsilon \sim \mathcal{N}(0,\sigma^2)$ con probabilidad $p_m$ por división | Mecánica estándar de evolución artificial |
| D4 | Lenguaje: **Python** (numpy/matplotlib; scipy para EDOs; visualización posterior con Pygame/Plotly) | Ecosistema científico; CompuCell3D también se scripta en Python |
| D5 | Especialización celular (Fase 4) = perfiles de parámetros con trade-offs, no código distinto por tipo | Mantiene un motor único; tipar = restringir espacio de parámetros |
| D6 | Si se quiere realismo de tejidos en Fase 4, evaluar **CompuCell3D** (Cellular Potts) antes de implementar la física propia | Framework open-source pensado para no expertos |
| D7 | Plan documentado en [plan.md](plan.md); este journal es la fuente de contexto para chats nuevos | |
| D8 | Teoría separada en `teoria/biologia/` (biología pura) y `teoria/modelizacion/` (matemáticas), con síntesis/especificación en `teoria/biologia/09` | Pedida por el usuario para aprender paso a paso |
| D9 | Decisiones biológico-teóricas: **T1** célula eucariota simplificada; **T2** el "genoma" = vector de parámetros θ (sin simular bases ni proteínas) | Detalle en doc 09 |

## Referencias clave

- Paper que respalda el enfoque mínimo: [Simulating is not always understanding (arXiv:2608.06998)](https://arxiv.org/abs/2608.06998)
- Estado del arte (difusión HPC-multicelular): [arXiv:2602.05017](https://arxiv.org/abs/2602.05017)
- Biología de la célula: Alberts *Molecular Biology of the Cell* (NCBI Bookshelf), OpenStax Biology 2e (gratuito, en español)
- Modelos: Monod equation, growth logístico, quimiosostat, Cellular Potts (Glazier & Graner 1993)
- Herramientas: [CompuCell3D](https://compucell3d.org/), NetLogo Models Library, proyecto E-Cell, CellML/BioModels

## Resumen de fases (detalle completo en plan.md)

- **Fase 0** — Teoría + especificación funcional de la célula genérica (estado, entradas, salidas, transiciones, muerte). Entregable: tabla de especificación.
- **Fase 1** — EDO de una célula (Monod + balance energético + residuo). Validaciones: crecimiento exponencial con recurso ilimitado; muerte por hambre; muerte por toxicidad.
- **Fase 2** — Población N células + recurso compartido + residuo global (quimiosostat/ABM). Fenómenos esperados: auge-caída.
- **Fase 3** — División binaria real + mutación ($p_m$, $\sigma$). Experimento: mutación vs. adaptabilidad.
- **Fase 4** — Espacio 2D con difusión + tipos celulares como perfiles de parámetros.

## Estado actual y siguiente paso

- [x] Plan completo escrito en `plan.md`
- [x] **Fase 0 completada** — especificación funcional de la célula genérica en `teoria/biologia/09-celula-generic.md` (documentos 01–09 + introducción a modelización). Bloque de **modelización completo** (00–04): un documento por fase del plan.
- [x] Repo git inicializado en la raíz (con `README.md` y `.gitignore`). Falta crear el remote en GitHub y hacer `git push`.
- [x] Export de la teoría a PDF con `python scripts/exportarTeoria.py` → `export/teoria.pdf` (generado, no versionado).
- [x] Diagramas ilustrativos (16 PNG en `teoria/imagenes/`, versionados) generados por `scripts/generar_diagramas.py` e incrustados en los 14 docs de la teoría.
- [ ] **Siguiente paso: arrancar la Fase 1** — diseñar y codificar el modelo EDO de una célula en Python (numpy + matplotlib), con los 3 casos de validación.

## Historial de conversaciones

- **2026-12-20 (chat 1):** introducción teórica de la célula genérica, base matemática inicial (Monod, logística, mutación gaussiana), búsqueda de papers/resources. Se creó `plan.md` con las 5 fases completas y decisiones técnicas. Se creó este journal.
- **2026-12-20 (chat 2):** creada la carpeta `teoria/` con documentación teórica completa: bloque **biología** (9 documentos: célula, orgánulos, membrana/transporte, metabolismo/ATP, ADN, ciclo celular, homeostasis/muerte, mutación, y 09 = síntesis/especificación de la célula genérica) y bloque **modelización** (00 = introducción al ciclo de modelización). Decisiones T1 (eucariota simplificada) y T2 (parámetros θ como genotipo, sin bases simuladas) registradas en el doc 09. El doc 09 contiene la especificación formal (pseudo-código por paso) = entregable de la Fase 0.
- **2026-12-20 (chat 4):** auditoría del repo (journal + plan + teoría + enlaces externos). Corregido: **faltaba la ecuación de consumo de recurso $dS/dt$ en la Fase 1**, que dejaba el sistema de EDOs sin cerrar (añadida, y $dW/dt$ reescrita en términos del flujo metabólico); notación unificada ($Y_{E/S}$, $Y_{W/S}$, $Y_{B/S}$, $V_{max}$ vs $\mu_{max}$, $K_{car}$ vs $K_s$); diagrama de estados del doc 09 redibujado (las flechas HAMBRE/MUERE estaban invertidas); doc 04 usa $m\cdot B$ (antes $m\cdot E$); enlaces de OpenStax rotos (el host `bio.stanford.edu` no existe) sustituidos por la portada del libro; citas de capítulos de Alberts rebajadas a títulos + edición (los números no eran consistentes entre docs); erratas varias. Añadida **tabla de parámetros** de Fase 1 (significado, default, rango, fuente) en `plan.md`, exigida por el doc 00 de modelización. Verificados los dos papers de arXiv (2608.06998 y 2602.05017). Iniciado el repo git.
- **2026-12-20 (chat 3):** revisión completa de todo el contenido (journal, plan y teoría) y correcciones: notación matemática en `plan.md` (residuo $dW/dt$ con signo correcto; logística de Fase 2 con término $1-N/K$ en vez del término colgando $\tfrac{1}{K}$); coherencia del rendimiento ATP en doc 04 (diagrama ~26–28 ATP de la cadena + 2 netos de glucólisis ≈ 30–32 totales; eficiencia ~30–35%); corrección biológica en doc 03 (la eliminación de CO₂ es difusión pasiva, no transporte activo; solo la absorción/endocitosis cuesta ATP); tasa de mutación en doc 08 (error bruto ~10⁻⁵ antes de proofreading/reparación → ~10⁻⁹–10⁻¹⁰ final); pseudo-código del doc 09: límite de absorción contra el recurso S disponible (antes contra E), notación unificada $W_{toxic}$, nota sobre mantenimiento $m·B$ vs $m·E$ de Fase 1; erratas y frases corruptas en varios docs; referencia del paper de arXiv:2608.06998 verificada (Gelens, Fábregas-Tejeda, Ramsey, Wenmackers & Smeets).

- **2026-12-20 (chat 6):** añadidos **diagramas ilustrativos** a la teoría: 12 PNG en `teoria/imagenes/` (niveles de organización, fábrica/subsistemas, flujos de membrana, balance energético, **ruta de la glucosa**, dogma central + θ, ciclo celular, homeostasis/muerte, mutación gaussiana + trade-off $p_m$, máquina de estados de la célula genérica, ciclo de modelización y cinética de Monod), generados por el nuevo script `scripts/generar_diagramas.py` (matplotlib; opciones `--solo`, `--salida`, `--formato`). Los 10 docs de `teoria/` los incrustan con rutas relativas `../imagenes/…` (se ven bien en GitHub/VS Code). Los diagramas ASCII que ya tenían su equivalente en imagen (niveles, flujo de frontera, ciclo celular, estados de la célula y ciclo de modelización) se **han eliminado** de los md para no duplicar; también la ruta de la glucosa pasó de ASCII a imagen. Queda un único bloque de código: el pseudo-código de la Especificación del doc 09. Ajustes de infraestructura: `exportarTeoria.py` reescribe ahora las rutas de imagen a relativas de la raíz al combinar los docs (pandoc se ejecuta con `cwd=RAIZ`), y el filtro `ajustaCodigo.lua` limita el ancho de las imágenes al 90% del área de texto **solo en LaTeX** (en HTML/markdown se quedan sin atributo para no ensuciarlos). PDF reconstruido: 25 páginas con las 12 figuras numeradas y verificadas página a página. A petición del usuario, todos los `.md` del repo llevan una nota de autoría IA como primera línea: `> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next` (los dos modelos usados en el historial de chats). En la exportación a PDF la nota **no** se repite por capítulo: `exportarTeoria.py` la lee de todos los docs, deduplica los modelos y los imprime en la portada (`IA: modelo1, modelo2`), que pasa a ser una página propia y contiene solo título, autor, fecha y modelos, **sin número de página ni pie**. La maquetación del PDF es: portada → **página en blanco** → **índice en página propia** → **página en blanco** → capítulos, con la paginación (pie y número) arrancando en el capítulo 1 como página 1. Cada documento de la teoría (cada título principal) **empieza en página nueva**. Los títulos del PDF se limpian del prefijo numérico del markdown ("01 — …" → "1. …"), ya que pandoc numera los capítulos automáticamente. El número de página sale **solo a la derecha** del pie (la plantilla de pandoc lo ponía también en el centro y se quitaba con `\fancyfoot[C]{}`).
- **2026-12-20 (chat 5):** creados el repo git (commit único, rama `master`, remote pendiente) y el script `scripts/exportarTeoria.py`: une los 10 docs de `teoria/` en un markdown con cabecera YAML (A4, fuentes Calibri/Consolas, portada, índice, saltos por documento, enlaces internos resueltos a anclas) y lo pasa por pandoc + `xelatex` para producir `export/teoria.pdf`. Añadido `scripts/ajustaCodigo.lua`, que reduce el tamaño de letra de cada bloque de código según su línea más ancha para que los diagramas ASCII no invadan el margen. Dependencias: pypandoc-binary y MiKTeX. Avisos de entorno resueltos: con pandoc 3.9 hay que desactivar el resaltado (`--syntax-highlighting=none`) porque el entorno `Highlighting` rompe con MiKTeX; `fancyvrb` está roto con el kernel LaTeX actual (error `'\relax' after \the`), por eso el filtro Lua usa el entorno `verbatim` de siempre; los glifos `∈`/`✔` (sin glifo en Calibri) y las vocales acentuadas dentro de modo matemático (Latin Modern Math no las tiene) se normalizan desde el script para no perder caracteres. `export/` queda en `.gitignore`. El doc 09 acorta la línea del pseudo-código de la línea 1 (ABSORBER) para que quepa.
- **2026-12-20 (chat 7):** completado el bloque de **modelización** con un documento por fase del plan: `01-modelo-EDO-una-celula.md` (Fase 1: variables E/S/W, Monod, sistema completo, eventos de división/muerte, tabla de parámetros, dinámica esperada, integración numérica), `02-poblacion-y-entorno.md` (Fase 2: logística con capacidad de carga K_car, quimiosostat con tasa de dilución D, fenómenos emergentes), `03-reproduccion-y-mutacion.md` (Fase 3: división con herencia de θ, mutación gaussiana p_m/σ, parámetros mutables, trade-off evolutivo, deriva), `04-espacio-tejidos-especializacion.md` (Fase 4: ecuación de difusión reacción-difusión, tipos celulares como perfiles de parámetros que restringen la mutación, Cellular Potts/CompuCell3D). Cada uno con figura propia (4 PNG nuevos: M01-sistema-ode, M02-quimiosostat, M03-mutacion-lineaje, M04-espacio-difusion, generados por `generar_diagramas.py` con las claves M01–M04), sección "Para la simulación" y fuentes, siguiendo la convención de los docs de biología. `exportarTeoria.py` exporta ahora los 14 docs en orden; PDF de 41 páginas con índice de 14 entradas y 16 figuras. READMEs actualizados (orden de lectura de modelización, recuentos).
