# Marco de corrección y plan de consolidación del informe final

Contrasta tres borradores: `informe_final_c.md` (**c**), `informe_final_g.md` (**g**) y `borrador_informe.md` (**borrador**). Toma la Entrega 1 como documento base que se modifica. Todo está verificado contra el notebook, las tablas congeladas de E10 y el MASTER_PLAN. Por ahora, solo contenido; el formato ACM va después.

**Regla:** lo que no esté en el notebook, en las tablas congeladas o en el registro no entra en el informe.

---

## 1. Criterios

- **Tono:** frases cortas y un término técnico definido una vez. Sin adjetivos de énfasis («contundente», «abrumadoramente», «demuestra»). Las cifras van en texto plano: 0,699 [0,678; 0,721].
- **Interpretación:** cada resultado se cuenta en tres pasos: cifra, qué significa y qué implica (o qué límite tiene). Una hipótesis se presenta como hipótesis.
- **Métricas:** solo las relevantes y comparables (§4.2).
- **Transparencia:** lo que no salió bien se dice: ucraniano, Detector en MBBMD, XL-Sum no concluyente, editores que editan de menos.
- **Nombres:** los de §2. Ningún código interno en el cuerpo.
- **Imágenes:** un marcador con su explicación (§5). Los diagramas de flujo los aporta el autor.
- **Cómputo:** en FLOPs, no en USD (§6).
- **Protagonistas de la discusión:** la evolución conceptual del problema, la modularidad como control explícito, la diferencia entre garantizar una operación y preservar el significado, y la anotación como forma de aprender la tarea (§4.6).

---

## 2. Nombres y términos

| Código interno | Nombre en el informe | Qué hace |
|---|---|---|
| B1 | **Detector** | Clasifica cada oración como objetiva (OBJ) o subjetiva (SUBJ). mDeBERTa-v3, umbral 0,50. |
| A | **Editor A · etiquetador** | Decide, palabra por palabra, conservar o borrar. mDeBERTa-v3 entrenado con WNC. |
| B | **Editor B · LLM solo-borrado** | Qwen2.5-7B que solo puede elegir conservar o borrar cada palabra (decodificación restringida). |
| C | **Editor C · LLM edición libre** | El mismo Qwen reescribe con edición mínima y puede sustituir palabras. |
| B5 | **Auditor** | Revisa cada edición en tres pasos: estructura, negación y NLI. No reescribe. |
| identidad | **Copia** | Línea base: devuelve la oración sin cambios. |

Por qué: «B1», «B» y «B5» se confunden entre sí. Los editores conservan su letra porque las tablas la necesitan.

**Cada conjunto de datos, por su función:**
- **CheckThat! 2025:** entrenar y evaluar el Detector.
- **WNC:** edición en inglés con referencia. Entrena A, da los ejemplos de B y C, y evalúa a los tres.
- **MBBMD:** marcas de sesgo en prensa española, sin oración corregida. Es un proxy.
- **XL-Sum:** noticias en español para probar el sistema completo, con referencias *silver*.

**Términos:**
- **«Referencia»** es la edición correcta de una oración (de WNC o *silver*). Las fuentes bibliográficas se llaman «trabajos» y se citan como [Autor año] en el borrador; en LaTeX pasan al formato numérico de ACM.
- **Tipos de salida:** copia (INTACT), edición (EDITED), vacía (EMPTY) o fallo (FAILED).
- **«Compatible con borrado»:** la referencia se obtiene solo borrando palabras.
- **Códigos internos** (D##, CM##, E##, R## y nombres de celdas): fuera del cuerpo. Van al Anexo B, para cotejar con el notebook.
- **Numeración:** «Figura n» y «Tabla n» por orden de aparición. Los nombres de archivo (F3, T2) solo aparecen en los marcadores.

---

## 3. Resultado del contraste

### 3.1 Base por sección

| Sección | Base | Por qué |
|---|---|---|
| Introducción | Nueva (§4.4) | El ejemplo de c y g («El incompetente ministro…») no muestra el propósito: claridad y síntesis frente a la desinformación. |
| Antecedentes | Tu léxico, sintetizado; la evolución del objetivo (§4.4); la tabla de retroalimentación de c | El léxico separa los conceptos; c muestra cómo se atendió cada observación. |
| Trabajo relacionado | c §2 | Más preciso. Une cada trabajo al proyecto, y los equipos que cita coinciden con la tabla oficial. |
| Datos | g §3.2, más las tablas de c (corpus y licencias) | g usa la analítica propia (F1b–F1d); c trae licencias y revisiones. |
| Método | c §4.1–4.2, g §4.3 (auditor) y g §4.4 (CM02) | c define bien la máscara y la reconstrucción; g explica en pasos el auditor y las referencias. |
| Resultados | Estructura de g, con las salvedades de c | g es más directo; c no sobreafirma. |
| Discusión | Tus ideas en dos frentes (§4.6), con la idea central de c §6.1 y los errores de g §6.1 | Tus ideas dan la estructura; c y g, la evidencia. |
| Limitaciones y ética | g §6.3–6.4, más la validez estadística de c | g es más breve; c precisa los límites estadísticos. |
| Conclusiones | Tus ideas en dos frentes (§4.6) | Incluyen el porqué de lo multilingüe y la transferencia. El trabajo futuro une tus líneas con las de c. |
| Reproducibilidad | g §7.2, más la salvedad de c | Repetir el análisis no es lo mismo que reentrenar. |

### 3.2 Errores y discrepancias, corregidos con el notebook

| # | Tema | Dónde | Qué dice el notebook o el registro | Se queda |
|---|---|---|---|---|
| 1 | «El auditor rechaza menos del 6 % en todos los conjuntos» | g, borrador | Vale para WNC y MBBMD (máximo 5,7 %). En XL-Sum es 1 de 11 en B (9,1 %) y 1 de 12 en C (8,3 %). | c |
| 2 | Un muestreo simple de 50 daría «unas 7 SUBJ» | g | 50 × 0,166 = 8,3 | c («unas 8») |
| 3 | Latencia por oración (A < 0,01 s; B 1,1 s; C 1,4 s) y «> 100× más rápido» | g (resumen y conclusiones), borrador | B 1,08 s y C 1,45 s se midieron en dev. Para A no hay medición aislada en el registro. | Ninguna versión: se reemplaza por FLOPs por oración (§6) |
| 4 | Costo de 2,50 USD | c, g, borrador | — | Se quita |
| 5 | Motivos de los recortes (modalidad, destilación, traducción, BABE, XLM-R) | g los da como hechos | El registro dice solo esto: el alcance se redujo al núcleo (D01) para priorizar la solidez y el bajo esfuerzo cuando el beneficio conceptual era bajo (D05). TAGFACT es pequeño (11 noticias, Entrega 1). D07 excluye XLM-R y BABE sin dar motivo. | Reducción del alcance para contener su crecimiento (*scope creep*), con el texto base de §4.4 |
| 6 | XLM-R se descartó «por la eficiencia de mDeBERTa en transferencia» | g | No hay evidencia: XLM-R no se evaluó | Se quita la razón |
| 7 | Cita de Antici et al. (2024) | g (título y autores inventados) | Título real: «A Corpus for Sentence-Level Subjectivity Detection on English News Articles», con 8 autores | c (Anexo) |
| 8 | «A supera a C en los pares no compatibles porque localiza mejor» | g | SARI premia coincidencias parciales, y A no puede sustituir palabras | c, sin la explicación causal |
| 9 | «El control de anclaje demuestra…» | g | Son 10 oraciones del mismo investigador: sugiere, no demuestra | c |
| 10 | «67 artículos» en MBBMD | g | Son 67 grupos de artículo (copias de agencia unidas) en train + test | Precisar |
| 11 | ¿SARI usa precisión o F1 para el borrado? | c lo dejó abierto | Precisión, como Xu et al. (2016): `use_f1_for_deletion=False`, comprobado contra `corpus_sari` en la celda 4.1b | g y borrador |
| 12 | «No hay Token-F1» | c | Está en `wnc.csv` y `xlsum.csv` | No se reporta: no añade nada a SARI y edit-F1 |
| 13 | «F1b–F1d no se suministraron» | c | Están en `artifacts/figures/E02/` | Se incluyen |
| 14 | Licencias «[Completar]» | g | Están en T1 y en c §3.6 | c |
| 15 | «El caso típico es borrar un no o un nunca» | borrador | No hay recuento que lo respalde | Se quita |
| 16 | Hipérboles («roza la perfección», «restituye el intervalo verdadero») | g | — | Tono neutro |
| 17 | Códigos internos en el texto (B2-Tag, D26, R09, CM02…) | c, g, borrador | — | Al Anexo B |
| 18 | «A dejó "por supuesto" como "por" y pasó la auditoría» | c, g, guía | No existe en las predicciones. Casos reales que pasaron la auditoría: A convirtió «el supuesto fraude» en «el fraude» (MBBMD) y «las más indignantes negaciones» en «las más negaciones» (XL-Sum) | Los casos reales |

Lo que coincide en las tres versiones está verificado: posiciones, líderes y medianas de CheckThat!, cifras de WNC, MBBMD y XL-Sum, auditor, desfase de B y números de CM02.

### 3.3 Comprobaciones que c dejó abiertas, cerradas aquí

- **SARI:** ver #11.
- **Categorías de MBBMD:**
  - El objetivo principal incluye lenguaje cargado y adjetivos subjetivos: 41 de 1.760 oraciones.
  - El complementario suma sensacionalismo, opiniones presentadas como hechos y atribución de intenciones: 110 oraciones.
  - La falta de atribución de fuentes queda fuera de ambos.
- **Los 6 AVISO de CM02:** son avisos no bloqueantes del validador de la guía, no errores. Se omiten del cuerpo.
- **Hiperparámetros:** la Tabla 2 recoge los que importan (tasa de aprendizaje, lote, épocas, umbrales y k). Para el resto, el informe remite al notebook.
- **Latencias:** ver #3.

---

## 4. Plan del informe final

### 4.1 De la Entrega 1 al informe final

| Entrega 1 | Informe final | Qué cambia |
|---|---|---|
| §2 Planteamiento (narrativa, motivación, alcance) | 1 Introducción y 2 Antecedentes | La narrativa se reenfoca en desinformación, claridad y síntesis, con un ejemplo nuevo. El objetivo inicial y su reducción pasan a Antecedentes, junto con el léxico. |
| §2.1 Revisión preliminar y §4 Revisión técnica (5 trabajos) | 3 Trabajo relacionado | Las 5 fichas pasan a 4 temas y a más de 7 trabajos, como pidió el profesor. |
| §2.2 Inserción de la propuesta | 1, contribuciones | Borrado estricto con un LLM, comparación A/B/C y evaluación en español. |
| §3 Datos (13 candidatos; cifras de las publicaciones) | 4 Datos | Los candidatos caben en un párrafo. Entra la analítica propia, XL-Sum vuelve al proyecto y las licencias quedan confirmadas. |
| §5 Metodología propuesta | 5 Método | Del flujo propuesto al ejecutado. Repasar la oración con el clasificador se sustituye por un auditor independiente, para no evaluar con el mismo modelo que decide. |
| §5.3 Evaluación: solo clasificador; versión traducida del test | 5 y 6 | Se evalúa también el rescate. La traducción no se hizo. |
| Alcance: «sin anotación manual»; «sin reescribir» | 5.4 y Editor C | Hay referencias *silver* validadas por el investigador, y el Editor C reescribe. Ambos cambios responden a la retroalimentación. |
| §6 Limitaciones (5) | 7.3 | Se conservan las 5 (omisión, encuadre, veracidad, cambio de sentido, contexto) y se suman las que surgieron al medir. |
| — | 6 Resultados, 7 Discusión, 8 Conclusiones, 9 Reproducibilidad | Secciones nuevas |

**Retroalimentación de la Entrega 1 y cómo se atendió** (tabla del informe, en 2.2; tomada de las notas de c y de g §1.3):

| Observación | Qué se hizo | Estado |
|---|---|---|
| Al menos 7 trabajos, incluidos los ganadores de CheckThat! y la edición por etiquetado | Sección 3 | Hecho |
| Analítica descriptiva propia | Sección 4 (Figuras 1–3) | Hecho |
| Definir la evaluación del rescate | SARI y edit-F1 en WNC; cobertura y edición fuera de marcas en MBBMD | Hecho |
| Explicitar baselines, modelos y particiones | Tablas 1 y 2 | Hecho |
| Confirmar licencias | Tabla 1 | Hecho |
| Comparar un etiquetador por token con un LLM restringido a borrar | Editor A frente a Editor B, más el Editor C | Hecho |
| Transferencia directa frente a traducción; IC por bootstrap | Transferencia directa e IC, sí; traducción, no | Parcial |
| Noticias colombianas y evaluación humana de la preservación | Sustituidas en parte por referencias *silver* validadas | Parcial: trabajo futuro |

### 4.2 Métricas: qué entra y qué sale

| Componente | En el cuerpo | Fuera, o en anexo |
|---|---|---|
| Detector | Macro-F1 oficial por archivo frente a TF-IDF, baseline oficial, mediana de los equipos y primer lugar. En MBBMD: F1, precisión y recall. | P/R por clase, PR-AUC, clase mayoritaria (una línea), MBBMD solo test, griego sin «Uncertain» (una nota) |
| Editores en WNC | SARI y edit-F1, en todos los pares y en los compatibles con borrado; % de oraciones editadas | EM, Token-F1, componentes de SARI, pista auditada (una línea), pares no compatibles (una línea) |
| Editores en MBBMD | Cobertura de marcas y edición fuera de marcas | Precisión proxy y % de oraciones intervenidas |
| Sistema completo en XL-Sum | SARI en SUBJ; % que necesitaba edición, por ruta; % editado en SUBJ | SARI combinado frente a media de estratos (nota en anexo), EM ponderado, edit-F1 total |
| Auditor | % de ediciones no aceptadas y cuántas explica la regla de negación | BERTScore, PPPL, cobertura de la pista auditada |
| Errores | Posición de los borrados: exacta, siguiente u otra | Recuentos por posición (anexo) |
| Cómputo | FLOPs por etapa y por oración | USD; minutos solo en reproducibilidad |

**Criterio:** entra lo que compara sistemas entre sí o con la literatura, y lo que explica un resultado. Esto sustituye la hoja de cifras del borrador (Anexo B), que se reduce al Anexo C.

### 4.3 Índice con contenido (unas 8.000 palabras de cuerpo)

En este índice, «§» remite a secciones de este marco; los números sin «§» son secciones del informe.

**Título (provisional):** *Detección de subjetividad y rescate por edición mínima en noticias: tres estrategias y su transferencia al español.*

**Resumen (unas 180 palabras).** Borrador en tono simple:

> Separar lo que una noticia reporta de cómo lo valora ayuda a leer con claridad, comparar medios y verificar. Muchas oraciones mezclan ambas cosas: descartarlas pierde el hecho, y conservarlas arrastra la opinión. Este trabajo detecta las oraciones subjetivas y compara tres formas de rescatarlas con una edición mínima: un etiquetador que decide qué palabras borrar (A), un LLM de 7B obligado a solo borrar (B) y el mismo LLM con libertad para reescribir (C). Un auditor revisa cada edición. El detector, un único modelo multilingüe, obtiene un macro-F1 de 0,699 [0,678; 0,721] en el test oficial de CheckThat! 2025 y supera a la mediana de los equipos en 8 de 9 archivos. En inglés (WNC), A supera con claridad a C y a B (SARI de 67,1, 47,5 y 42,5) con unas mil veces menos cómputo por oración. Obligar al LLM a solo borrar garantiza la forma de la salida, pero no que borre la palabra correcta. En español la tendencia se repite, sin diferencias concluyentes. La mayor pérdida ocurre antes del editor: el 32 % de las oraciones que el detector deja sin editar necesitaba corrección.

**1. Introducción (unas 700 palabras)**
- 1.1 Propósito: desinformación, claridad y síntesis de noticias, con el ejemplo de dos medios (texto base en §4.4).
- 1.2 Qué propone el trabajo: Detector, editor (A, B o C) y Auditor, en una línea, y las 5 preguntas.
- 1.3 Tres contribuciones: borrado estricto con un LLM, comparación pareada A/B/C con IC y protocolo de referencias *silver*.

**2. Antecedentes (unas 700 palabras)**
- 2.1 Léxico desambiguador: tabla de 8 términos en dos ejes y tres casos límite (§4.4).
- 2.2 Del objetivo inicial al alcance ejecutado (§4.4), con la tabla de retroalimentación (§4.1).

**3. Trabajo relacionado (unas 900 palabras), en cuatro temas**
- Detección de subjetividad: Wiebe, Antici, Ruggeri y los equipos de 2025.
- Neutralización y sesgo: Pryzant, Spinde y Rodrigo-Ginés (×3).
- Edición por etiquetado y decodificación restringida: compresión por borrado (Filippova), LaserTagger, FELIX, Geng, PICARD y Outlines.
- Evaluación: SARI, EASSE, bootstrap y NLI.
- Cierre: la brecha de la Entrega 1, actualizada.

**4. Datos (unas 800 palabras)**
- Tabla 1 (T1): corpus, función, tamaño y licencia.
- Un párrafo sobre los candidatos: de 13 se usan 4, y XL-Sum vuelve al proyecto.
- Analítica propia: Figura 1 (F1), Figura 2 (F1b) y Figura 3 (F1c y F1d, en dos paneles).
- Una frase sobre el aislamiento del test.

**5. Método (unas 1.300 palabras)**
- 5.1 Flujo: `[FIGURA 4: informe/flujo_general_v2.jpg]`. Unidades, máscara K/D y reconstrucción.
- 5.2 Componentes: Tabla 2 (T2) y `[FIGURA 5: informe/flujo_a.png | flujo_b.png | flujo_c.png]`.
- 5.3 Auditor: los tres pasos y las dos pistas; la principal es la salida sin auditar.
- 5.4 Evaluación:
  - las métricas de §4.2;
  - las referencias *silver* en cuatro pasos, con el control de anclaje;
  - los IC por bootstrap: la unidad de remuestreo de cada conjunto y el caso griego.
- 5.5 Disciplina: todo se ajustó en dev y el test se ejecutó una sola vez. Opcional: una tabla de 3 filas con la elección de k.

**6. Resultados (unas 1.500 palabras).** Cada subsección sigue la plantilla de §4.5.
- 6.1 Detector: Figura 6 (F3) y una tabla de 9 filas.
- 6.2 Editores en inglés: Figura 7 (F4).
- 6.3 Español: Figura 8 (F5) y la tabla de rutas frente al tipo de edición (de c, 3×5).
- 6.4 Auditor: Figura 9 (F6).
- 6.5 Cómputo: tabla de FLOPs estimados (§6).

**7. Discusión (unas 1.300 palabras), en dos frentes (§4.6)**
- 7.1 Resultados y reflexiones metodológicas: 7 ejes. En el de garantías van la Figura 10 (F7) y una tabla de 3 o 4 ejemplos reales de la celda 5.7g.
- 7.2 Aprendizajes del proceso: 6 observaciones del investigador.
- 7.3 Limitaciones: las 5 de la Entrega 1 y las que salieron al medir.
  - muestra pequeña;
  - referencias *silver*;
  - MBBMD como proxy;
  - una sola semilla;
  - sin corrección por comparaciones múltiples;
  - posición hipotética frente a los equipos.
- 7.4 Ética: los 3 riesgos de g.

**8. Conclusiones y trabajo futuro (unas 700 palabras), en dos frentes (§4.6)**
- 8.1 Conclusiones metodológicas y de resultados, con el porqué de lo multilingüe y la transferencia.
- 8.2 Aprendizajes del desarrollo.
- 8.3 Trabajo futuro.

**9. Reproducibilidad (unas 300 palabras)**
- Notebook por etapas, artefactos con sha256, pesos en Hugging Face y datos en zip.
- Hardware y FLOPs (§6).
- La conservación de las claves al documentar el código, en dos frases.

**Anexos**
- **A.** Comparaciones pareadas seleccionadas (T4 reducida).
- **B.** Trazabilidad: cada afirmación con su decisión y su celda.
- **C.** Cifras clave: solo las de §4.2, incluidas las desfavorables.

### 4.4 Textos base: introducción y antecedentes

**1.1 Propósito y ejemplo**

> La desinformación no llega solo como noticias falsas; también llega como ruido. Muchas noticias mezclan lo que pasó con la opinión de quien lo cuenta, y cada medio le da su propio encuadre. Separar el hecho del juicio exige un esfuerzo que el lector rara vez puede hacer, y comparar medios o resumir lo ocurrido se vuelve difícil. Este trabajo busca aportar claridad: recuperar, oración por oración, lo que la noticia reporta sin la carga valorativa del autor. Ese núcleo sirve para comparar medios, sintetizar noticias y alimentar la verificación de hechos. El sistema no decide si un hecho es verdadero.

Ejemplo construido: dos medios cuentan el mismo hecho.

| | Oración | Rescate |
|---|---|---|
| Medio 1 | «El gobierno, por fin, aprobó la esperada reforma tributaria, que sin duda reactivará la economía.» | «El gobierno aprobó la reforma tributaria.» Basta borrar. |
| Medio 2 | «El gobierno impuso a la fuerza una reforma tributaria impopular que hundirá a la clase media.» | «El gobierno aprobó una reforma tributaria.» Hay que borrar y, además, sustituir «impuso a la fuerza» por «aprobó». |

- **Valoración del autor:** «por fin», «esperada», «a la fuerza», «impopular».
- **Pronóstico del propio medio, sin fuente:** «que sin duda reactivará la economía», «que hundirá a la clase media».
- **Lectura:**
  - Clasificar la oración entera no sirve: descartarla pierde el hecho y conservarla arrastra la opinión.
  - Las dos versiones rescatadas dicen lo mismo, y así se ve qué añadió cada medio.
  - Las tres estrategias del trabajo responden a este caso: borrar con un etiquetador (A), borrar con un LLM restringido (B) o permitir sustituir (C).

**2.1 Léxico desambiguador** (síntesis del glosario del autor)

El problema mezcla términos que suelen confundirse. Se ordenan en dos ejes: la valoración del autor (eje 1) y la modalidad del hecho (eje 2).

| Término | Qué es | En este trabajo |
|---|---|---|
| Aserción realis no evaluativa | Afirma un hecho o un acto declarativo ocurrido —lo que el medio reporta que pasó, sea verdadero o falso— sin valoración del autor | Objetivo inicial; el sistema final lo aproxima por el eje 1 |
| Carga evaluativa o subjetividad editorial (eje 1) | Juicios de valor, opiniones, lenguaje cargado y postura del autor | Lo que mide y edita el sistema (etiqueta de CheckThat!) |
| Modalidad realis/irrealis (eje 2) | Lo ocurrido frente a lo hipotético o proyectado | Fuera del sistema final: no había datos en español |
| Aserción irrealis no atribuida | Pronóstico, hipótesis o especulación del propio medio, sin un acto o una fuente que la respalde | El objetivo inicial la descartaba; hoy solo sale si el editor la trata como opinión |
| Neutralidad NPOV | Criterio de Wikipedia: quita el lenguaje cargado y conserva atenuadores y posturas atribuidas | Referencia de edición en inglés (WNC) |
| Sesgo mediático intraoracional | Marcas de parcialidad dentro de una oración | Proxy en español (MBBMD); BABE se descartó |
| Veracidad | Correspondencia con la realidad comprobada | Fuera de alcance |
| Sesgo de cobertura, selección o agenda | Qué noticias se publican y cuáles no, aunque cada una sea neutra | Fuera de alcance: no ocurre dentro de la oración |

Tres casos límite:
- «El alcalde despilfarró 500 millones»: la valoración está en el verbo; borrar no basta, hay que sustituir.
- «El ministerio no publicó el contrato»: borrar «no» cumple la regla de solo borrar, pero invierte el hecho.
- «El ministerio firmará el decreto»: un pronóstico en tono neutro pasa como objetivo, porque no hay filtro de modalidad.

**2.2 Del objetivo inicial al alcance ejecutado**

> El objetivo inicial era más amplio: quedarse con las aserciones realis no evaluativas de una noticia, es decir, descartar tanto la valoración del autor (eje 1) como sus pronósticos y especulaciones (eje 2). No había datos en español para entrenar ninguno de los dos ejes, ni siquiera para la primera idea: un encoder monolingüe en español. Por eso el plan fue encadenar modelos maduros en un flujo modular y sacar señales implícitas de conjuntos creados para otros fines: subjetividad (CheckThat!), neutralización en Wikipedia (WNC), sesgo en prensa española (MBBMD) y resúmenes de noticias (XL-Sum).
>
> Antes de implementar, el alcance se acotó a propósito para evitar que creciera sin control (*scope creep*). El proyecto se concentró en el eje 1, que era el núcleo del objetivo inicial, y conservó lo esencial del diseño: módulos separados, un flujo de punta a punta y la comparación de estrategias. Quedaron fuera, como trabajo futuro, las extensiones con poco beneficio relativo o sin datos para evaluarlas: el filtro de modalidad y la regla de atribución (en español solo había TAGFACT, con 11 noticias), la destilación con dos LLM, la traducción de datos, la cascada híbrida y el contexto de párrafo.

### 4.5 Interpretación de los resultados (lo que dirá el informe)

**Detector.** Macro-F1 de 0,699 [0,678; 0,721] en el test multilingüe. Supera al baseline oficial y a la mediana de los equipos en 8 de 9 archivos; la excepción es el ucraniano (0,584 frente a 0,630 del baseline oficial). En griego quedaría primero de 14, en una posición hipotética.
- *Qué significa:* un solo modelo multilingüe, sin datos externos, compite con los equipos y funciona en idiomas que no vio, como el rumano (0,753).
- *Qué implica:* sirve como filtro. Pero frente a las marcas de MBBMD en español logra un F1 de 0,128 (precisión 0,073, recall 0,512): marca como subjetivas muchas oraciones que MBBMD no anota. Las dos tareas no definen lo mismo; no es solo cuestión de idioma.

**Editores en inglés (WNC).** SARI: A 67,1, C 47,5, B 42,5. edit-F1: 0,640, 0,317 y 0,089. Todas las diferencias son claras.
- *Qué significa:* el etiquetador, entrenado en 11 minutos, supera al LLM de 7B con ejemplos. Obligar al LLM a solo borrar no ayuda: edita el 24 % de las oraciones y, cuando borra, acierta la palabra el 20 % de las veces.
- *Qué implica:* la garantía de «solo borrar» no asegura elegir bien qué borrar. En una tarea local y bien definida, la supervisión pesa más que el tamaño. Se comparan estrategias completas, así que no se aísla una causa única.

**Editores en español (MBBMD).** Cobertura de marcas: A 0,264, C 0,170, B 0,019. Edición fuera de marcas: C 4,68 %; A y B 1,31 %.
- *Qué significa:* A, entrenado solo en inglés, transfiere parte de lo aprendido sin tocar de más. C toca 3,6 veces más palabras no marcadas.
- *Qué implica:* la transferencia del editor funciona solo en parte: incluso con A, tres de cada cuatro marcas quedan sin tocar.

**Sistema completo (XL-Sum).** SARI en SUBJ: A 56,8, C 44,8, B 43,6 (la copia da 25,3). Ninguna diferencia es concluyente con n = 25. El 32 % [16; 52] de lo que el Detector manda a copia necesitaba edición. En SUBJ, la referencia edita el 76 % de las oraciones, y los editores entre el 32 % y el 48 %.
- *Qué significa:* el orden visto en inglés se repite, pero la muestra no alcanza para confirmarlo. La mayor pérdida ocurre antes del editor, y además los editores editan menos de lo necesario.
- *Qué implica:* en español conviene mejorar primero el filtro y la muestra de evaluación, antes que el editor.

**Auditor.** No acepta como mucho el 5,7 % de las ediciones en WNC y MBBMD. La regla de negación explica 5 de los 12 rechazos de B en WNC y 12 de los 13 de A en MBBMD.
- *Qué significa:* detecta contradicciones, sobre todo negaciones borradas. No detecta otros cambios de sentido ni de gramática: aceptó que A convirtiera «el supuesto fraude» en «el fraude» (una sospecha pasa a ser un hecho) y «las más indignantes negaciones» en «las más negaciones».
- *Qué implica:* es una red de seguridad, no un certificado de calidad. Por eso el resultado principal es la salida sin auditar.

**Desfase de B.** A borra la palabra exacta el 92,3 % de las veces. B, el 19,9 %; el 22,0 % cae en la palabra siguiente y el 57,0 % en otra posición.
- *Qué significa:* el error de B no es solo un desfase fijo: corregirlo restando una posición no lo arreglaría.
- *Hipótesis, no probada:* B pierde la correspondencia entre la lista numerada de palabras y la secuencia de acciones.

**Cómputo.** Estimación teórica (§6): del orden de 10^17 FLOPs en total, casi todo en la inferencia de Qwen. Por oración, unos 10^10 en A frente a unos 10^13 en B y C.
- *Qué implica:* A es mejor y, por oración, unas mil veces más barato.

### 4.6 Discusión y conclusiones: tus ideas, validadas y organizadas

**Criterio editorial (adoptado).** Cuatro ideas dan identidad al artículo y llevan el peso de la discusión:
1. la evolución conceptual del problema;
2. la modularidad como forma de control explícito;
3. que garantizar una operación no es preservar el significado;
4. la anotación como forma de aprender la tarea.

El resto las complementa. La discusión no repite resultados ni enumera decisiones de implementación.

#### 4.6.1 Validación de tus ideas

Solo lo que cambia; lo demás está respaldado por el notebook.

| Idea (tu versión) | Veredicto | Cómo queda |
|---|---|---|
| Costo de unos 2,50 USD | Quitar | FLOPs: A usa unas mil veces menos cómputo por oración que B y C (§6) |
| Latencia de A menor de 0,01 s | Quitar | No hay medición aislada; se usa FLOPs |
| «El enrutamiento envía a copia el 32 % de las oraciones que requerían edición» | Corregir el denominador | El 32 % de lo que va a copia necesitaba edición. En la población, unas 2 de cada 3 oraciones que necesitan edición caen en la ruta de copia (cálculo derivado, 0,834 × 0,32 / 0,393, sin IC) |
| «B5 bloquea eficazmente contradicciones y negaciones» | Matizar | Las detecta: la regla de negación explica 12 de los 13 rechazos de A en MBBMD. No se midió cuántas se le escapan |
| «B queda limitado por su desfase +1 (22 %)» | Completar | B acierta la palabra el 20 % de las veces; el 22 % cae en la siguiente y el 57 % en otra posición. No es solo un desfase |
| La especialización supera al LLM de 7B | Respaldada, con salvedad | A tuvo 28.043 pares; B y C, 8 y 16 ejemplos. No aísla el efecto del tamaño |
| Modularidad frente a SFT, LoRA, DPO o LLM propietarios | Perspectiva, no resultado | No se comparó con esas técnicas: va como reflexión y como trabajo futuro |
| «El protocolo híbrido ofreció la mayor consistencia» | Observación | No hubo acuerdo entre anotadores. Apoyo: el agente propuso 8 marcas y el investigador añadió 28; acuerdo en T2 del 55,8 %; control de anclaje con F1 de 0,73 frente a 0,211 |
| «Demuestra que definir la tarea es tan determinante como el modelo» | Cambiar «demuestra» por el dato | El mismo Detector pasa de F1 0,128 a 0,332 en MBBMD solo al cambiar qué cuenta como marca |
| «Abandono del enfoque monolingüe» | Respaldada (confirmada por el autor) | La primera idea fue un encoder monolingüe en español. Sin datos en español para entrenarlo, se pasó a un encoder multilingüe y a la transferencia; la Entrega 1 ya recoge ese cambio |
| Sistemas abiertos, sin infraestructura propietaria | Respaldada, con precisión | Todos los modelos del sistema son de pesos abiertos. Las referencias *silver* sí usaron un LLM propietario (Claude) como asistente |
| C multiplica por 3,6 la edición fuera de marcas; segmentación con SaT | Respaldadas | — |

#### 4.6.2 Discusión (sección 7 del informe)

**7.1 Resultados y reflexiones metodológicas** (en tu orden de prioridad)
1. **Especialización frente a capacidad general.** Un modelo pequeño ajustado para la tarea superó al LLM de 7B con ejemplos (SARI de 67,1 frente a 47,5 y 42,5), y con unas mil veces menos cómputo por oración. El tamaño no garantiza el desempeño en una tarea concreta. La comparación no aísla el tamaño, porque A tuvo mucha más supervisión.
2. **Modularidad, control y auditabilidad.** Encadenar modelos especializados y reglas deterministas deja ver y ajustar cada etapa: umbrales fijados en dev, máscaras, estados de salida y veredictos del Auditor. Es un camino complementario al control implícito en los pesos (SFT, LoRA, DPO), con menos costo y menos dependencia tecnológica. No se comparó con esas técnicas.
3. **Garantías estructurales frente a semánticas.** La decodificación restringida asegura que B solo borre, no que borre lo correcto: acierta la palabra el 20 % de las veces (Figura 10). Del mismo modo, el Auditor detecta negaciones borradas, pero aceptó «el supuesto fraude» → «el fraude». Aquí van la tabla de ejemplos y el desfase de B, presentado como hipótesis.
4. **Transferencia entre idiomas, dominios y tareas.** Los datos de entrenamiento miden fenómenos parecidos, no iguales, y eso deja dudas sobre qué se transfiere. En MBBMD, el Detector marca muchas oraciones que el corpus no anota (F1 de 0,128; recall de 0,512).
5. **Granularidad y propagación de errores.** La oración no siempre es una unidad homogénea, y una decisión binaria temprana no tiene vuelta atrás: el 32 % de lo que va a copia necesitaba edición.
6. **Anotación híbrida humano–IA.** Juicio humano a ciegas, propuesta de un LLM y adjudicación humana, con control de anclaje. Es una vía para construir referencias con pocos recursos. Son referencias *silver* de un solo investigador, no un gold.
7. **Priorización experimental.** Se privilegió validar la arquitectura sobre optimizar hiperparámetros (una configuración, una semilla). Se reutilizaron capacidades maduras, como la segmentación de oraciones (SBD) con SaT.

**7.2 Aprendizajes del proceso** (observaciones del investigador, no hallazgos medidos)
1. **Definición del problema.** Se separaron conceptos que al inicio se solapaban: objetividad, subjetividad, factualidad, veracidad, verificabilidad, neutralidad y sesgo (léxico de 2.1). El objetivo de largo plazo quedó en extraer aserciones factuales verificables y analizar cómo se formulan.
2. **Datos y reformulación.** La primera idea fue un encoder monolingüe en español. La falta de datos en español, para subjetividad y aún más para factualidad y modalidad, llevó a un encoder multilingüe y a la transferencia.
3. **Complejidad lingüística.** Fue difícil distinguir lo valorativo, lo calificativo, lo especulativo y lo dubitativo, sobre todo en español. El investigador y el LLM coincidieron solo en el 55,8 % de las decisiones sobre valoración.
4. **Anotar enseña la tarea.** El criterio cambió durante la anotación. Los pilotos y la revisión de las primeras decisiones fueron necesarios antes de fijar el protocolo.
5. **Complementariedad humano–IA.** El LLM aportó propuestas y el investigador conservó el juicio: aceptó 7 de las 8 marcas propuestas y añadió 28 propias.
6. **La desinformación es interdisciplinaria.** El encuadre, el lenguaje polarizante y la manipulación narrativa piden PLN, lingüística, periodismo y ciberseguridad.

#### 4.6.3 Conclusiones (sección 8 del informe)

**8.1 Conclusiones metodológicas y de resultados**
- **Empírica.** La especialización supervisada fue más eficaz y más barata que las estrategias generativas en WNC. En español la evidencia es limitada (25 oraciones por grupo).
- **Arquitectónica.** La modularidad y las restricciones explícitas dan control, trazabilidad y diagnóstico de errores, pero no garantizan que se preserve el significado.
- **Metodológica.** La correspondencia entre tarea, datos y métricas decide la validez: cambiar qué cuenta como marca lleva el F1 del Detector de 0,128 a 0,332.
- **Conceptual.** Una clasificación binaria de subjetividad no basta para extraer contenido factual: faltan la modalidad, la atribución y una unidad menor que la oración.
- **Por qué multilingüe y transferencia** (texto base):

> El proyecto apunta a noticias en español. La primera idea fue un encoder monolingüe en español, pero no hay datos de entrenamiento en español para ninguna de las dos tareas. CheckThat! 2025 no incluye español, y no existe un corpus de noticias en español con oraciones neutralizadas. Anotarlo estaba fuera del alcance. Por eso el diseño se apoya en la transferencia. El Detector se entrena en cinco idiomas a la vez, porque entrenar con varios idiomas transfiere mejor [Antici 2024; equipos de 2025]. Los editores aprenden en inglés (WNC).
>
> Los resultados muestran dónde funciona. El Detector transfiere bien a idiomas que no vio, dentro de la misma tarea: rumano 0,753, polaco 0,623. El Editor A lleva al español parte de su precisión: cobertura de 0,264 con un 1,31 % de edición fuera de marcas.
>
> La transferencia falla en dos casos: cuando cambia la definición de la tarea (en MBBMD, F1 de 0,128) y cuando el error del filtro no tiene vuelta atrás (32 % de pérdida en la ruta de copia). La lección: la transferencia multilingüe resuelve el modelo, no los datos. El siguiente paso es una evaluación propia en español (noticias colombianas) y compararla con traducir los datos.

**8.2 Aprendizajes del desarrollo**
- Definir la tarea es parte del resultado.
- Anotar con apoyo de un LLM, sin ceder el juicio, es viable y enseña la tarea.
- Con modelos abiertos y pocos recursos (unos 10^17 FLOPs y unas 4,4 h de GPU) se puede construir un sistema auditable.
- El PLN cubre una parte acotada, la que ocurre dentro de la oración, del problema de la desinformación.

**8.3 Trabajo futuro** (por prioridad)
1. **Nueva granularidad.**
   1. Dividir cada oración en proposiciones simples: *split-and-rephrase* [Narayan et al. 2017], o hechos atómicos [Min et al. 2023].
   2. Descontextualizarlas: resolver correferencia, anáfora y elipsis para que cada una se entienda sola (*decontextualization*) [Choi et al. 2021].
   3. Borrar o neutralizar la valoración.
   4. Condensar, de forma recursiva: compresión de oraciones [Filippova et al. 2015] o resumen extractivo.
2. **Datos en español** que distingan factualidad, modalidad, incertidumbre y carga valorativa. Con ellos: el filtro de modalidad realis/irrealis y una evaluación humana ciega con noticias colombianas.
3. **Cerrar brechas del sistema:**
   - corregir dónde borra B;
   - probar una cascada con auditoría: A por defecto y C cuando borrar no baste;
   - comparar con traducir los datos (*translate-train* y *translate-test*).
4. **Validar la anotación híbrida** con anotadores independientes y medir su acuerdo.
5. **Comparar paradigmas:** modular frente a monolítico y frente a adaptación (SFT, LoRA, DPO), en eficacia, costo y auditabilidad.
6. **Aplicaciones:** análisis retórico, detección de narrativas y evaluación de las prácticas discursivas de los medios.

**Términos de PLN para tu «separación de frases»:**
- *Split-and-rephrase* (descomposición proposicional): dividir una oración compleja en oraciones simples sin perder el significado.
- *SBD* (detección de límites de oración) es otra cosa: partir un texto en oraciones. Ya se usa, con SaT.
- *Decontextualization:* reescribir una oración para que se entienda fuera de su contexto.
- *Sentence compression:* acortar una oración, a menudo solo borrando palabras, como hace A.

---

## 5. Figuras y tablas

### 5.1 Marcadores y explicación de las figuras generadas por el notebook

Cada marcador va en el texto como `[FIGURA n: archivo]`, seguido de la leyenda propuesta.

- **`[FIGURA 1: E10/F1_datos_checkthat.png]`**
  - *Muestra:* oraciones por idioma y clase en CheckThat!, desarrollo a la izquierda y test oficial a la derecha.
  - *Se lee:* SUBJ es minoritaria en todos los idiomas (entre el 16 % y el 46 %), y su proporción cambia entre desarrollo y test (árabe, del 43 % al 30 %).
  - *Mensaje:* por eso se usa macro-F1 y el umbral se fija en desarrollo. El test incluye 4 idiomas que el Detector no vio.
- **`[FIGURA 2: E02/F1b_longitud_checkthat.png]`**
  - *Muestra:* longitud de las oraciones OBJ y SUBJ en los cinco idiomas de entrenamiento.
  - *Mensaje:* las dos clases se solapan; la longitud no distingue lo subjetivo. Sí cambia entre idiomas.
- **`[FIGURA 3: E02/F1c_longitud_wnc_mbbmd.png | E02/F1d_longitud_xlsum.png]`**
  - *Muestra:* (a) las oraciones de MBBMD son más largas que las de WNC (mediana de 30 frente a 24 palabras); (b) los artículos de XL-Sum tienen una mediana de 771 palabras y un pico de notas muy cortas.
  - *Mensaje:* el Editor A, entrenado con WNC, enfrenta en español oraciones más largas. Los artículos se segmentan en oraciones antes del Detector.
- **`[FIGURA 6: E10/F3_b1_checkthat.png]`**
  - *Muestra:* macro-F1 del Detector por archivo (punto negro, con IC) frente a TF-IDF (círculo), baseline oficial (cuadrado), mediana de los equipos (barra) y primer lugar (triángulo). Bajo la línea punteada, los idiomas no vistos.
  - *Mensaje:* supera al baseline y a la mediana en 8 de 9 archivos, todos menos el ucraniano. Queda por debajo del primer lugar, salvo en griego.
- **`[FIGURA 7: E10/F4_wnc.png]`**
  - *Muestra:* SARI y edit-F1 en WNC. Punto lleno: todos los pares; punto hueco: los compatibles con borrado.
  - *Mensaje:* A está muy por encima de B y C en ambas métricas. En los pares que se resuelven borrando, A llega a 92,8 y B se queda en 48,7: con la misma restricción, resultados muy distintos.
- **`[FIGURA 8: E10/F5_espanol.png]`**
  - *Muestra:* cobertura de marcas (izquierda), edición fuera de marcas (centro) y SARI de XL-Sum por ruta (derecha).
  - *Mensaje:*
    - A cubre más marcas que B tocando lo mismo fuera de ellas.
    - C toca 3,6 veces más palabras no marcadas.
    - En XL-Sum el orden se repite, pero los IC se solapan.
- **`[FIGURA 9: E10/F6_b5.png]`**
  - *Muestra:* ediciones aceptadas, inciertas y rechazadas por el auditor.
  - *Mensaje:* acepta casi todo (al menos el 94 % en WNC y MBBMD). B tiene la mayor proporción de rechazos, aunque es el que menos edita.
- **`[FIGURA 10: E10/F7_d26.png]`**
  - *Muestra:* dónde cae cada borrado respecto del de la referencia.
  - *Mensaje:* A borra la palabra exacta el 92 % de las veces. B solo el 20 %: el 22 % cae en la siguiente y el 57 % en otra posición.

### 5.2 Diagramas del autor: validación y marcadores

Revisados: `flujo_general.png` (v1), `flujo_general_v2.jpg` (v2), `flujo_a.png`, `flujo_b.png` y `flujo_c.png`. No se regeneran; los ajustes de imagen van en la etapa de formato.

- **`[FIGURA 4: informe/flujo_general_v2.jpg]`.** Se usa v2, porque en v1 la copia de la ruta OBJ entra al auditor.
  - *Leyenda propuesta:* El Detector envía cada oración a copia (OBJ) o a un editor (SUBJ). A, B y C son alternativas que reciben la misma entrada; no van en serie. El Auditor revisa solo las ediciones y deja dos salidas: sin auditar (la principal) y auditada. En WNC y MBBMD los editores se evalúan sin el Detector; solo XL-Sum recorre el flujo completo.
- **`[FIGURA 5: informe/flujo_a.png | informe/flujo_b.png | informe/flujo_c.png]`**, en tres paneles.
  - *Leyenda propuesta:* A etiqueta cada palabra como conservar o borrar, con un umbral de 0,59, y reconstruye la oración. B produce la misma máscara con un LLM que, en cada paso, solo puede elegir conservar o borrar. C reescribe con libertad y responde «Rewritten: …» o «[EMPTY]». A y B comparten la reconstrucción, que garantiza que la salida solo borra palabras; C puede sustituirlas. Una salida que no cumple el formato cuenta como fallo y no se repara.

**Validación.** Los diagramas coinciden con el notebook en modelos, umbral 0,50, τ = 0,59, k = 8 y 16, procesador de logits, `Rewritten:` y `[EMPTY]`, fallos sin reparar, auditor en tres pasos y dos pistas. Las diferencias se resuelven así:

| # | Diagrama | Diferencia con el notebook | Ahora (contenido) | En formato |
|---|---|---|---|---|
| 1 | General v1 | La copia de la ruta OBJ entra al auditor | Se usa v2 | — |
| 2 | A, B y C | Todo pasa por el auditor, pero solo revisa ediciones | Lo aclara la leyenda | Nota en el diagrama |
| 3 | Todos | Parece que WNC y MBBMD pasan por el Detector | Lo aclara la leyenda | Nota en el diagrama |
| 4 | Todos | Lista EM, Token-F1 y «coste» | El texto usa las métricas de §4.2 y FLOPs | Quitar o ajustar |
| 5 | B | No dice «sin ajuste fino», y C sí | Lo dice el texto (Tabla 2) | Añadir |
| 6 | C | «Normalización de salida» es un control de formato | Lo aclara la leyenda | Renombrar |
| 7 | A | Título «K/D» y caja «KEEP/DELETE» | — | Unificar |

**Para la etapa de formato:**
- el tercio inferior de v2 está borroso y con texto deformado («Eficacla», «MGBMD», pie ilegible);
- el pie de v2 usa códigos internos («B4», «flujo D»);
- A, B y C repiten el flujo general;
- para ACM, el diagrama general queda mejor en horizontal.

### 5.3 Figuras del notebook

No se regeneran (decisión del autor). F2 sale del informe: la reemplaza la Figura 4. Se aceptan detalles menores:
- prefijos «F1.», «F2.»… y códigos internos (D07, D26, D29) dentro de las imágenes;
- la leyenda de F5, que tapa la barra de C;
- el formato de miles en inglés de F1b–F1d.

### 5.4 Tablas

| Archivo | Destino |
|---|---|
| T1 datos | Tabla 1 (sección 4) |
| T2 modelos | Tabla 2 (sección 5) |
| T3 resumen | Se reemplaza por las tablas de §5 y el Anexo C |
| T4 pares | Anexo A, reducida |
| T5 costes | Se reemplaza por la tabla de FLOPs estimados (§6) |
| T6 ejemplos | 3 o 4 ejemplos en la sección 7.1 |
| Rutas × tipo de edición | De c (Tabla 10), en la sección 6.3 |

---

## 6. Cómputo en FLOPs y hardware

Decisión del autor: el notebook no cambia. El informe da una **estimación teórica**, con la fórmula y los supuestos a la vista.

- **Por qué FLOPs:** no dependen del hardware, así que permiten comparar los tres editores entre sí.
- **Método:** entrenamiento ≈ 6·N·T; inferencia ≈ 2·N·T. N son los parámetros sin embeddings (mDeBERTa-v3, unos 86 M; Qwen2.5-7B, unos 7 × 10^9). T son los tokens procesados.
- **Supuestos:**
  - unos 40 tokens por oración;
  - prompts de unos 1.500 tokens con k = 8 (B) y k = 16 (C);
  - sin relleno;
  - se ignora el costo extra de la atención, menos del 5 % con estas longitudes.

| Etapa | FLOPs (orden) |
|---|---|
| Entrenamiento del Detector (8 épocas) | ~10^15 |
| Entrenamiento de A (5 épocas) | ~10^15 |
| Selección de k en dev (B y C, k = 4, 8 y 16) | ~10^17 |
| Test de A, B y C (WNC, MBBMD y XL-Sum) | ~10^17, casi todo en B y C |
| Detector sobre las 127.125 candidatas de XL-Sum | ~10^15 |
| Auditor (NLI, BERTScore y PPPL) | ≤ 10^15 |
| **Total** | **~10^17**; más del 95 % es inferencia de Qwen |
| **Por oración** | **A ~10^10; B y C ~10^13** |

- **Hardware** (sección 9): GPU en la nube (RTX PRO 4000 Blackwell, 24 GB) y estación de trabajo local (64 GB de RAM, RTX A2000 de 12 GB).
- **Tiempo de GPU registrado:** unas 4,4 h. Sin USD.

---

## 7. Decisiones y pendientes

**Decisiones del autor (2026-12-04):**
- **Estación de trabajo:** se menciona igual que la nube, sin detallar etapas.
- **Recortes:** se presentan como reducción del alcance para evitar el *scope creep* (texto base en §4.4).
- **Diagramas:** se usan los subidos, validados y con marcador; la imagen se ajusta en la etapa de formato.
- **Notebook:** sin cambios. Los FLOPs van como estimación teórica y las figuras no se regeneran.
- **Léxico desambiguador:** va en Antecedentes, sintetizado en una tabla de dos ejes (§4.4).
- **Introducción:** se reenfoca en desinformación, claridad y síntesis, con el ejemplo de dos medios (§4.4).
- **Discusión y conclusiones:** en dos frentes, metodológico y de aprendizajes, con tus ideas validadas (§4.6).
- **Enfoque monolingüe:** la primera idea fue un encoder monolingüe en español; se recoge en 2.2, 7.2 y 8.1.
- **Título:** el de §4.3, como provisional.
- **Bibliografía:** la lista final del Anexo, aprobada.

**Estado:** la versión consolidada está en `informe/consolidado/informe_consolidado.md` (2026-12-04), con sus figuras numeradas en `informe/consolidado/figuras/`. Queda la etapa de formato con la plantilla ACM.

---

## Anexo. Verificación de la bibliografía

Se comprobaron en la fuente (ACL Anthology, CEUR-WS, arXiv, DOI, Zenodo, Hugging Face) las 39 entradas únicas de c y g. Todas existen, salvo dos de g.

| Entrada | Estado | Corrección |
|---|---|---|
| Antici et al. (2024) | **c bien, g mal** | Título: «A Corpus for Sentence-Level Subjectivity Detection on English News Articles», LREC-COLING 2024, pp. 273–285, con 8 autores (Antici, Ruggeri, Galassi, Korre, Muti, Bardi, Fedotova, Barrón-Cedeño). «NewsSD-ENG» es el corpus, no el título. Torroni no es autor. |
| Kauf e Ivanova (2023) | **g mal** | Título real: «A Better Way to Do Masked Language Model Scoring», ACL 2023 (short papers), pp. 925–935 |
| Efron y Tibshirani (1993) | Menor | «1993, Chapman & Hall» (o «1994, Chapman & Hall/CRC») |
| mDeBERTa-v3-base-mnli-xnli | Completar | Citar también el artículo que pide la ficha: Laurer, van Atteveldt, Casas y Welbers (2024), *Political Analysis* 32(1), 84–100, doi:10.1017/pan.2023.20 |
| Equipos de CheckThat! 2025 | URL exactas | CEUR-WS Vol-4038: CEA-LIST paper_69, TIFIN paper_72, QU-NLP paper_58, SmolLab_SEU paper_86, XplaiNLP paper_90, CSECU-Learners paper_57, AI Wizards paper_70; el overview es paper_51 |
| Frohmann et al. (2024) | Completar | pp. 11908–11941 |
| Wardle y Derakhshan (2017) | Bien | El PDF del Consejo de Europa no se pudo abrir (bloquea la descarga automática); los metadatos se confirmaron por búsqueda |
| El resto | Bien | Coinciden título, autores, año, publicación, páginas y URL o DOI |

**Verificadas además, para las secciones 3 y 8.3:**
- Narayan, Gardent, Cohen y Shimorina (2017). «Split and Rephrase». EMNLP 2017, pp. 606–616. aclanthology.org/D17-1064
- Choi, Palomaki, Lamm, Kwiatkowski, Das y Collins (2021). «Decontextualization: Making Sentences Stand-Alone». TACL 9, pp. 447–461. aclanthology.org/2021.tacl-1.27
- Filippova, Alfonseca, Colmenares, Kaiser y Vinyals (2015). «Sentence Compression by Deletion with LSTMs». EMNLP 2015, pp. 360–368. aclanthology.org/D15-1042
- Min et al. (2023). «FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation». EMNLP 2023, pp. 12076–12100. aclanthology.org/2023.emnlp-main.741

**Lista final (aprobada):**
- Las 29 entradas de c, corregidas.
- Las 4 anteriores. Filippova va en la sección 3, como antecedente directo de A (compresión como etiquetado conservar/borrar); las otras tres, en trabajo futuro.
- De g, solo las que el texto use: PICARD (Scholak et al., 2021) y Outlines (Willard y Louf, 2023), si la sección 3 menciona la decodificación restringida; Berg-Kirkpatrick et al. (2012) y Field y Welsh (2007), para el bootstrap pareado y por grupos.
- Se omiten Guo et al. (calibración), Mosbach et al., Conneau et al. (XLM-R no se evaluó), Kauf e Ivanova y Dror et al., salvo que el texto los necesite.
