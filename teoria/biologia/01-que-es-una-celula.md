> IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next

# 01 — Qué es una célula

## La teoría celular

Tres principios fundamentales (siguiendo a Schleiden, Schwann y Virchow, s. XIX):

1. **Todos los organismos vivos están formados por células.**
2. **La célula es la unidad básica de la vida**: es la menor entidad que realiza todas las funciones vitales (nutrirse, energizarse, responder, reproducirse).
3. **Toda célula procede de otra célula preexistente** (por división; nunca aparición espontánea).

Consecuencia directa para el proyecto: nuestra célula simulada debe realizar las funciones del punto 2, y para "nacer" debe ser producida por otra célula (división). Ningún organismo aparece de la nada.

## Escalas

| Entidad | Tamaño típico | Referencia |
|---|---|---|
| Molécula pequeña (glucosa) | ~1 nm | |
| Virus | 20–300 nm | |
| Bacteria típica | 1–5 µm | |
| **Célula animal genérica** | 10–30 µm | |
| Célula vegetal | 10–100 µm | |
| Ovocito humano | ~100 µm | casi visible a simple vista |
| Neurona con axón | hasta ~1 m de largo | caso extremo de especialización |

En la simulación trabajaremos en **unidades relativas sin escalas físicas absolutas**: lo importante son las relaciones (energía disponible vs. consumida), no los micrómetros.

## Procariotas vs. eucariotas

| | Procariota (bacteria) | Eucariota (animal / planta / hongo) |
|---|---|---|
| Núcleo | No; ADN libre en el *nucleoide* | Sí; ADN encerrado en el núcleo |
| Orgánulos con membrana | No | Sí (mitocondrias, retículo, Golgi…) |
| Reproducción | fisión binaria simple | mitosis + citocinesis |
| Complejidad | menor | mayor |

![Dos tipos de célula: una bacteria procariota y una célula animal eucariota](../imagenes/01-procariota-vs-eucariota.png)

**Decisión teórica T1:** modelaremos una **célula eucariota genérica simplificada**. Tratamos la mitosis de forma abstracta (doc 06); lo que nos importa es el *presupuesto energético*, no la mecánica molecular completa.

## Niveles de organización

Nos centramos en el nivel **célula** (nuestra unidad de simulación). La Fase 4 del plan introduce tejidos: grupos de células que comparten medio.

![Niveles de organización biológica: la célula es la unidad de simulación del proyecto](../imagenes/01-niveles-organizacion.png)

## ¿Qué hace que algo esté "vivo"?

Las funciones vitales que toda célula realiza y que nuestro modelo debe cubrir:

1. **Intercambio con el entorno**: captar materia y energía, expulsar residuos (docs 03 y 04).
2. **Metabolismo**: transformar nutrientes en energía y biomasa (doc 04).
3. **Almacenar y usar información**: ADN → proteínas (doc 05).
4. **Mantener el equilibrio interno**: homeostasis (doc 07).
5. **Reproducirse**: crecer y dividirse (doc 06).
6. **Variar**: la reproducción no es perfecta → mutación (doc 08).

## Para la simulación

- La célula es la **unidad atómica** del simulador: un agente con estado interno y frontera.
- Debe tener: frontera permeable, presupuesto energético, material genético (codificado como parámetros), capacidad de crecer, dividirse y morir.

## Fuentes

- Alberts et al., *Molecular Biology of the Cell*, cap. 1 — [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK21054/)
- OpenStax *Biology 2e*, caps. "The Chemical Foundations of Life", "The Cell" y "Structure and Function of Plasma Membranes" — [openstax.org/details/books/biology-2e](https://openstax.org/details/books/biology-2e)
- Khan Academy, [Estructura de la célula](https://es.khanacademy.org/science/biology/structure-of-a-cell)