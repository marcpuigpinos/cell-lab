> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# Teoría — De la célula viva al modelo matemático

Documentación teórica del proyecto, organizada en dos bloques:

| Bloque | Carpeta | Contenido |
|---|---|---|
| **Biología** | [biologia/](biologia/) | Qué es y qué hace una célula genérica. Solo la ecuación puntual que hace falta; las ecuaciones completas van en el otro bloque. |
| **Modelización** | [modelizacion/](modelizacion/) | Cómo traducir esa biología a ecuaciones y simulación. |

Las figuras que ilustran los documentos están en [imagenes/](imagenes/): 16 diagramas generados por [scripts/generate_diagrams.py](../scripts/generate_diagrams.py) (antes `generar_diagramas.py`) y 6 ilustraciones biológicas generadas con el modelo de imagen `qwen-image-2.1-turbo` y revisadas a mano. Todas están versionadas a propósito, no son artefactos.

## Orden de lectura (bloque biológico)

Lee en orden; cada documento asume el anterior.

1. [01 — Qué es una célula](biologia/01-que-es-una-celula.md) — teoría celular, escalas, tipos
2. [02 — Orgánulos y estructura](biologia/02-organulos-y-estructura.md) — las "piezas" y sus funciones
3. [03 — Membrana y transporte](biologia/03-membrana-y-transporte.md) — cómo entra comida y salen residuos
4. [04 — Metabolismo y energía](biologia/04-metabolismo-y-energia.md) — el ATP, la "moneda energética"
5. [05 — ADN, genes y proteínas](biologia/05-adn-genes-y-proteinas.md) — la información hereditaria
6. [06 — Ciclo celular y reproducción](biologia/06-ciclo-celular-y-reproduccion.md) — cómo se divide una célula
7. [07 — Homeostasis y muerte celular](biologia/07-homeostasis-y-muerte-celular.md) — regulaciones, apoptosis, necrosis
8. [08 — Mutación y variación](biologia/08-mutacion-y-variacion.md) — errores de copia y evolución
9. [09 — La célula genérica](biologia/09-celula-generic.md) — **síntesis**: especificación completa de la célula que vamos a simular

Después, en el bloque de [modelización](modelizacion/) — un documento por fase del plan:

- [00 — Introducción a la modelización](modelizacion/00-introduccion-modelizacion.md) — cómo se pasa de la biología a las ecuaciones
- [01 — El modelo EDO de una célula](modelizacion/01-modelo-EDO-una-celula.md) — Fase 1: el sistema de EDO de una célula
- [02 — Población y entorno](modelizacion/02-poblacion-y-entorno.md) — Fase 2: competencia por recurso, quimiosostat
- [03 — Reproducción y mutación](modelizacion/03-reproduccion-y-mutacion.md) — Fase 3: división con herencia y mutación gaussiana
- [04 — Espacio, tejidos y especialización](modelizacion/04-espacio-tejidos-especializacion.md) — Fase 4: difusión, rejilla y perfiles de parámetros

## Convención

- Cada documento termina con una sección **"Para la simulación"** que conecta la teoría con lo que habrá que implementar (puente hacia `modelizacion/` y [plan.md](../plan.md)).
- Las fuentes se citan al final de cada documento.