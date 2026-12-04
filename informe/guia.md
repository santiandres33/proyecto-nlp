## GUÍA TEMPORAL PARA ESCRIBIR EL INFORME (se borra antes de entregar)

Resumen en lenguaje simple de qué se hizo y qué salió. Todas las cifras salen de las celdas de arriba; las figuras y tablas citadas están en 5.7 y en `artifacts/figures/E10/`.

**1. La pregunta.** Muchas oraciones de noticias mezclan hechos con opinión del autor. El proyecto hace dos cosas:
- detecta esas oraciones (**B1**);
- intenta «rescatarlas» editando lo mínimo para quitar la carga valorativa sin tocar los hechos.

Se comparan tres formas de rescatar:
- **A**, un modelo pequeño que decide qué palabras borrar;
- **B**, un LLM (Qwen 7B) obligado a solo borrar;
- **C**, el mismo LLM con libertad para sustituir palabras.

**B5** revisa cada edición para detectar si cambió el significado (negación, contradicción). Ver F2 y T2.

**2. Los datos (T1, F1).**
- **CheckThat! 2025:** oraciones etiquetadas OBJ/SUBJ en varios idiomas. Entrenan y evalúan B1; el test es el oficial del concurso.
- **WNC:** pares de Wikipedia en inglés (oración sesgada → versión neutral). Entrenan A y dan los ejemplos de B y C. Su test mide los tres rescatadores.
- **MBBMD:** noticias en español con marcas de lenguaje valorativo. Solo se evalúa: es un proxy, porque marca palabras pero no trae la oración corregida.
- **XL-Sum (español):** noticias reales. Se evalúa el sistema completo en 50 oraciones de test: 25 que B1 manda a OBJ y 25 a SUBJ. Sus referencias son *silver*: las propuso un LLM y el investigador validó cada una (CM02).

**3. Cómo se evalúa.**
- **Métricas:** macro-F1 con el evaluador oficial para B1. Para los rescates, SARI, que premia borrar, conservar y añadir lo mismo que la referencia, y edit-F1, que mide si se tocaron las mismas palabras. También EM y Token-F1.
- **Intervalos de confianza:** cada cifra lleva su IC 95 % por bootstrap, con 10.000 réplicas y los mismos remuestreos para A, B y C. Que el IC de una diferencia no toque el 0 indica una diferencia clara.
- **Disciplina con el test:** todo se ajustó con dev; el test se ejecutó una sola vez (E09).

**4. Qué salió.**
- **B1 (F3):** macro-F1 de 0,699 en el test multilingüe. Supera al baseline oficial en 8 de 9 archivos, todos menos el ucraniano. En una posición hipotética quedaría 1.º en griego y 2.º en árabe.
- **WNC (F4, T4):** A es claramente el mejor (SARI 67,1, frente a 47,5 de C y 42,5 de B), y todas las diferencias son claras. B, que solo borra, queda por debajo de C. Una de las razones: a menudo borra la palabra siguiente a la que debía (22 % de sus borrados; F7, D26).
- **Español (F5):**
  - En MBBMD, A cubre más marcas que B, y C edita bastante más fuera de las marcas (4,7 % frente a 1,3 %).
  - En XL-Sum, A tiene el SARI más alto en SUBJ (56,8, frente a 44,8 y 43,6), pero con 25 oraciones no hay diferencias concluyentes.
- **B1 como filtro:** el 32 % [16; 52] de las oraciones que B1 manda a OBJ (copiar sin editar) necesitaba corrección según la referencia. Es una pérdida que ningún rescatador puede recuperar.
- **B5 (F6):** acepta casi todo; rechaza o deja inciertas menos del 6 % de las ediciones.
- **Costo (T5):** unas 4,4 h de GPU en total, unos 2,50 USD.

**5. Limitaciones para el informe.**
- XL-Sum tiene solo 25 oraciones por estrato y referencias *silver*, que pueden tener sesgo de estilo de LLM, sobre todo frente a C.
- MBBMD es un proxy y no una referencia de reescritura.
- A se entrenó solo en inglés y se aplica al español.
- La posición frente a los equipos de CheckThat! es hipotética.
- No se reentrenó todo para confirmar (D31, omitida); la reproducibilidad se comprueba con la recuperación de los pesos y una ejecución completa reutilizando lo guardado.
- Los IC no se corrigen por comparaciones múltiples.

**6. Dónde está cada cosa.**
- Decisiones: `MASTER_PLAN.md`, §8.1.
- Registro de cada ejecución: `MASTER_PLAN.md`, §9.
- Tablas completas: `artifacts/metrics/E10-analisis-58d757cae68d/`.
- Pesos: repositorios de Hugging Face (D22, D32).







# Temp

Resumen ejecutivo del proyecto (resultados de E09 y E10)
En pocas palabras: el detector de subjetividad funciona bien y está al nivel de los equipos de CheckThat! 2025. Para editar las oraciones, un modelo pequeño entrenado para la tarea (A) le gana con claridad a un LLM de 7B que aprende con ejemplos (B y C). Todo el cómputo costó unos 2,50 USD. La parte más débil es el paso de inglés a español, porque ahí la evidencia es escasa.

Qué se buscaba
El proyecto detecta oraciones de noticias que mezclan hechos con opinión (B1). Luego intenta "rescatarlas" con la edición mínima: quitar la carga valorativa sin tocar los hechos. Se compararon tres formas de hacerlo y una auditoría automática (B5) revisa que la edición no cambie el sentido.

Hallazgos principales
El detector (B1) es competitivo.

Macro-F1 de 0,699 [0,678; 0,721] en el test oficial multilingüe.
Supera al baseline oficial y a la mediana de los equipos en 8 de 9 idiomas; el ucraniano es la excepción.
En una posición hipotética quedaría 1.º en griego y 2.º en árabe. Es hipotética porque B1 no participó en la competencia.
El modelo pequeño especializado (A) es el mejor rescatador. En el test de WNC (inglés) obtiene un SARI de 67,1, frente a 47,5 de C y 42,5 de B. SARI va de 0 a 100 y mide cuánto se parece la edición a la de referencia. Todas las diferencias son claras. Además, A borra la palabra correcta en el 92 % de los casos. Con 11 minutos de entrenamiento, hacer la tarea específica rinde más que un modelo general grande.

Obligar al LLM a "solo borrar" (B) no funcionó.

Cumple siempre la regla de solo borrar, pero casi no edita: deja intacto el 75 % de las oraciones.
Cuando borra, acierta la palabra solo el 20 % de las veces. Otro 22 % cae en la palabra siguiente, un desfase sistemático (D26).
Con libertad para reescribir (C), el mismo LLM mejora, pero es más invasivo: edita fuera de las zonas marcadas 3,6 veces más que A (4,7 % frente a 1,3 % de las palabras).
En español la tendencia se mantiene, pero no está demostrada.

En XL-Sum, A vuelve a ganar (SARI 56,8, frente a 44,8 de C y 43,6 de B). Con solo 25 oraciones por grupo, ninguna diferencia es concluyente.
Los tres sistemas editan menos de lo necesario: la referencia pedía intervenir en el 76 % de las oraciones subjetivas y A editó el 32 %.
El cuello de botella es el filtro, no el editor. El 32 % [16; 52] de las oraciones que B1 marca como objetivas (y que, por tanto, se copian sin editar) sí necesitaba corrección. Ningún rescatador puede recuperar esa pérdida.

La auditoría (B5) sirve contra contradicciones, no garantiza calidad. Rechaza o deja en duda menos del 6 % de las ediciones. No detecta cuando se pierde información: A dejó "por supuesto" como "por" en español y la edición pasó la auditoría.

Qué implica
Si hubiera que elegir una estrategia: A, porque es la más precisa, la menos invasiva y la más barata. Su límite es que necesita datos etiquetados; en español se aplicó sin entrenar con datos en español.
El LLM con restricción de borrado no se recomienda en su forma actual, por el desfase en la palabra que borra.
Mejoras con más retorno: el filtro de entrada (B1 en español) y una muestra de evaluación en español más grande, antes que un editor más sofisticado.
Límites de estas conclusiones
El proyecto mide subjetividad y neutralización. No mide veracidad ni verificabilidad de los hechos.
La muestra en español es de 50 oraciones, con referencias silver: las propuso un LLM y las validó el investigador. Eso puede favorecer el estilo de C.
MBBMD solo sirve como indicador aproximado, porque marca palabras pero no trae la oración corregida.
No se reentrenó todo para confirmar los resultados (D31, omitida).