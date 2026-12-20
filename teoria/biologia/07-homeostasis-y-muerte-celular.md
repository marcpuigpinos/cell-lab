> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 07 — Homeostasis y muerte celular

Una célula no es un saco pasivo: **regula activamente su estado interno** y tiene programas de autodestrucción cuando el daño es irreversible. Esta es la lógica de los "dos interruptores" de supervivencia del simulador.

## Homeostasis: mantener el equilibrio

La célula mantiene estables:

- **pH interno** (ligeramente alcalino, ~7,2–7,4)
- **concentración iónica** (poco Na⁺ dentro, mucho K⁺; bomba sodio-potasio, doc 03)
- **potencial de membrana** (~−70 mV)
- **temperatura y osmolaridad** (entrada/salida de agua por osmosis)

Todo esto **cuesta ATP** (transporte activo). Si el metabolismo falla, los gradientes se desmoronan → muerte.

Mecanismos típicos:

- **Retroalimentación negativa**: si X sube, se frena su propia producción (ej. exceso de glucosa → almacenamiento).
- **Respuestas al estrés**: escasez de oxígeno → cambiar a metabolismo anaerobio; daño en ADN → detener el ciclo (doc 06) y reparar.

**Para el modelo:** la homeostasis se traduce en **umbrales y realimentaciones**: si la energía cae, la célula prioriza mantenimiento sobre crecimiento; si el residuo sube, se frena el metabolismo o se activa la muerte.

## Dos formas de morir

| | Apoptosis (muerte programada) | Necrosis (muerte traumática) |
|---|---|---|
| Causa | programa genético activado (daño irreparable, envejecimiento, señales) | daño físico/químico agudo (falta extrema de nutrientes/oxígeno, toxina) |
| Proceso | la célula se "desmonta ordenadamente": se fragmenta y sus restos son reciclados por vecinos | la célula **revienta**: contenido al exterior |
| Consecuencia en el entorno | limpia: los lisosomas/vecinos reciclan | **ensucia**: el contenido se convierte en residuo tóxico para las células vecinas |
| Análogo en el simulador | `muerte()` con reciclaje de biomasa al medio | `necrosis()` que libera residuo extra al medio |

Este matiz es importante para el proyecto: la muerte no es solo "desaparecer", es **devolver materia al sistema**, de forma limpia (apoptosis) o sucia (necrosis). La necrosis crea realimentación negativa sobre la propia población (más muerte → más residuo → más muerte): base de los ciclos de colapso de Fase 2.

![Homeostasis y los dos interruptores de muerte: apoptosis (limpia) y necrosis (sucia)](../imagenes/07-homeostasis-muerte.png)

## Residuos: el papel de los lisosomas

- **Autofagia**: la célula se come a sí misma parcialmente para reciclarse en hambruna (mecanismo real de supervivencia a corto plazo: consume su propia biomasa para generar ATP).
- **Lisosomas**: digieren desechos y orgánulos viejos. Si un residuo no se puede digerir o acumula, es tóxico.

**Para el modelo:** la autofagia es una regla opcional muy interesante: "si la energía < umbral de hambre pero la biomasa > 0, consume biomasa para obtener energía". Permite que una célula sobreviva periodos cortos de escasez.

## Envejecimiento (opcional, para el futuro)

Acortamiento de telómeros → senescencia → límite de ~50 divisiones (doc 06). Para la célula genérica lo dejamos fuera; candidato a parámetro en fases avanzadas.

## Para la simulación

1. **Umbrales de muerte:**
   - Energía < $E_{min}$ sostenida → necrosis (o apoptosis si hay biomasa que reciclar).
   - Residuo del medio > $W_{toxic}$ → estrés → mayor mortalidad.
2. **Prioridad de gastos:** mantenimiento > crecimiento (la célula "llena la tripa" antes que "crear").
3. **Reciclaje al morir:** la biomasa de la célula muerta vuelve al medio (apoptosis) o se convierte en residuo (necrosis).
4. **Estrés metabólico opcional:** alta concentración de residuo reduce la eficiencia metabólica (no mata directamente, frena).

## Fuentes

- OpenStax *Biology 2e*, cap. "Apoptosis" (dentro de "Cell Communication and the Cell Cycle") — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Muerte celular](https://es.khanacademy.org/science/biology/cell-division)
- Alberts et al., *Molecular Biology of the Cell* (6ª ed.), capítulos "The Cell Cycle" y "Programmed Cell Death" — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)