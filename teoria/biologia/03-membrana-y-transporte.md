> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 03 — Membrana y transporte

La membrana plasmática es la **frontera inteligente** de la célula: una bicapa de lípidos con proteínas incrustadas que decide qué entra y qué sale. Es la base física de "comerse" y "ensuciar" el entorno, las dos cosas que vamos a simular.

## Estructura

- **Bicapa lipídica**: fosfolípidos con cola hidrófoba (que huye del agua) y cabeza hidrófila. El resultado es una película que solo deja pasar libremente a moléculas pequeñas y apolares (O₂, CO₂).
- **Proteínas de membrana**: canales, bombas y receptores que mueven o detectan moléculas específicas.
- **Fluido-mosaico** (modelo del *mosaic fluid*): la membrana no es rígida; los lípidos y proteínas se mueven lateralmente.

## Transporte pasivo (a favor de gradiente, no gasta energía)

| Mecanismo | Qué hace | Analogía |
|---|---|---|
| **Difusión simple** | Moléculas pequeñas pasan directamente por la bicapa (O₂ entra, CO₂ sale) | Abrir la ventana cuando hace calor |
| **Difusión facilitada** | Canales/proteínas llevan moléculas polares (glucosa, iones) | Puerta con guardián |
| **Osmosis** | Difusión de agua a través de la membrana, hacia el lado más concentrado | Nivelarse los dos recipientes |

La clave: el transporte pasivo se mueve **a favor del gradiente de concentración** y se autodescancela cuando el gradiente se iguala.

## Transporte activo (en contra de gradiente, gasta ATP)

- **Bomba de sodio-potasio**: la más famosa; exporta 3 Na⁺ e importa 2 K⁺ gastando 1 ATP. Mantiene el potencial de la célula.
- **Endocitosis**: la membrana se pliega y **engloba** partículas grandes → las mete en vesículas ("comerse" materia así: fagocitosis/pinocitosis).
- **Exocitosis**: vesículas internas **se fusionan** con la membrana y **expulsan** su contenido (residuos, neurotransmisores).

**Dato clave para el proyecto:** la célula "come" por *endocitosis* (partículas grandes, gasta ATP) o por transportadores (moléculas pequeñas, pasivo o activo según el caso); "defeca" los gases pequeños (CO₂, O₂) por **difusión simple** (pasiva, no gasta ATP) y los residuos grandes por *exocitosis* (gasta ATP). Matiz importante para el modelo: la **absorción es costosa** (transportadores + gradientes), pero la **eliminación de CO₂ es gratis** (sale sola a favor de su gradiente).

![La bicapa lipídica y sus mecanismos de transporte: difusión simple, difusión facilitada, ósmosis, transporte activo, endocitosis y exocitosis](../imagenes/03-bicapa-y-transporte.png)

## Potencial de membrana y señalización

La membrana mantiene una diferencia de carga eléctrica (aprox. −70 mV en neuronas) y receptores que detectan moléculas del entorno (hormonas, nutrientes). Esto permite que la célula **responda** a su medio: más nutriente → más absorción; toxina → cerrarse.

En la simulación, "responder" se traduce en funciones de decisión: `tasa_absorción = f(concentración_externa)`.

## La membrana como barrera de supervivencia

Si la célula pierde integridad (rotura, exceso de presión osmótica), el contenido se derrama y muere. La osmosis puede incluso reventarla en medios demasiado diluidos (hemólisis) o deshidrarla en medios demasiado concentrados (crenación). Para nuestra célula genérica bastará con un **umbral de integridad**.

## Para la simulación

De toda esta biología sale un esquema de **flujo por la frontera**:

![Flujos por la frontera de la célula: entra nutriente, salen CO₂ y residuos](../imagenes/03-flujos-membrana.png)

1. **Tasa de absorción** creciente con la concentración externa, con saturación (no puede absorber infinitamente rápido) → precursora de la cinética de Monod.
2. **Coste energético**: absorber y expulsar resta de la energía.
3. **Residuo** que aparece como subproducto, proporcional al metabolismo.
4. Intercambio **unidireccional y local**: lo que una célula absorbe o expulsa afecta al medio compartido.

## Fuentes

- OpenStax *Biology 2e*, cap. "Membrane Transport" — [openstax.org/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Transporte de membrana y osmosis](https://es.khanacademy.org/science/biology/membrane-transport-and-physiology-of-transport)
- Alberts et al., cap. 11 — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)