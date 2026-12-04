# Detección de subjetividad y rescate de contenido factual reportado mediante edición mínima: comparación de tres estrategias y transferencia al español

Santiago Andrés Sarmiento Bernal — Universidad de los Andes

## Resumen

Las noticias pueden combinar afirmaciones sobre el mundo con valoraciones del autor dentro de una misma oración. Clasificar y descartar las oraciones subjetivas implica, por tanto, perder parte del contenido factual reportado. Se propone un sistema modular que detecta subjetividad y compara tres estrategias de rescate: etiquetado supervisado de unidades léxicas para su eliminación (A), un modelo de lenguaje con decodificación restringida a borrado (B) y el mismo modelo con edición mínima libre (C). Una auditoría independiente examina las ediciones. El detector mDeBERTa-v3 obtiene macro-F1 de 0,699 [0,678; 0,721] en la prueba multilingüe de CheckThat! 2025. En Wiki Neutrality Corpus, A alcanza SARI de 67,1, frente a 42,5 de B y 47,5 de C; las diferencias pareadas favorecen a A. En español, las marcas de MBBMD y una muestra estratificada de XL-Sum con referencias *silver* validadas aportan evidencia de transferencia, aunque no establecen superioridad general entre los editores. El borrado restringido garantiza la subsecuencia, pero no la selección semántica correcta. El enrutamiento y la conservación del significado siguen siendo limitaciones centrales.

**Palabras clave:** detección de subjetividad, edición de texto, borrado restringido, transferencia multilingüe, neutralización, inferencia en lenguaje natural.

## 1. Introducción

### 1.1. Problema y motivación

La reducción del ruido informativo es un problema distinto de la verificación de la información. La producción y difusión de contenidos digitales permite que una misma noticia combine afirmaciones, valoraciones, inferencias y predicciones. El lector debe distinguir estos componentes antes incluso de intentar verificar lo reportado. El marco de desorden informativo de Wardle y Derakhshan [1] y la investigación sobre lenguaje subjetivo de Wiebe et al. [2] permiten situar este problema sin asumir que subjetividad y desinformación son fenómenos equivalentes. Una opinión puede ser legítima y una afirmación redactada de forma objetiva puede ser falsa.

La detección de subjetividad a nivel de oración ofrece una primera aproximación a la separación entre información reportada y valoración. Sin embargo, una decisión binaria no permite distinguir por sí sola qué parte de una oración puede conservarse. Considérese «El incompetente ministro firmó el decreto». Si se retiene la oración original, también se retiene el juicio sobre el ministro; si se elimina completa, se pierde la afirmación sobre la firma. La supresión localizada de «incompetente» ofrece una tercera posibilidad: conservar el evento reportado sin reproducir esa valoración explícita. El objetivo del proyecto consiste en estudiar esta alternativa y sus límites.

En otros casos la misma operación es insuficiente. En «El alcalde despilfarró 500 millones», la valoración está incorporada al predicado; borrar «despilfarró» destruye la relación que conecta al sujeto con la cifra. Sustituirlo por «gastó» podría recuperar una formulación menos valorativa, pero introduce una decisión de reescritura. Asimismo, la eliminación de «no» en «El ministerio no publicó el contrato» invierte la afirmación. Estos ejemplos construidos ilustran por qué el borrado es una restricción de edición y no una garantía semántica.

La motivación práctica es producir una representación auxiliar de las afirmaciones de una noticia que pueda alimentar procesos posteriores de análisis y verificación, sin reemplazar la fuente original. La investigación se concentra en noticias en español, para las cuales la exploración inicial del proyecto no identificó un corpus de entrenamiento directamente equivalente a CheckThat! y otro de pares periodísticos de neutralización que permitieran cubrir todo el flujo. Esta limitación conduce a evaluar la transferencia desde datos disponibles en otros idiomas y dominios.

### 1.2. Delimitación conceptual

Se adopta la definición operativa de subjetividad de CheckThat! Task 1 [3]: identificar si la oración expresa la postura, opinión o valoración del autor. OBJ y SUBJ son etiquetas de ese constructo y no certificaciones de hechos. Una oración SUBJ puede contener información factual reportada; una OBJ puede incluir una predicción, una afirmación errónea o una atribución cuya veracidad no ha sido comprobada.

Por **contenido factual reportado** se entiende aquí aquello que el texto presenta como afirmación acerca del mundo o como acto declarativo, incluidos los elementos necesarios para respetar su alcance: negación, atribución, modalidad, entidades y cantidades. El **rescate** consiste en intentar conservar ese contenido y reducir la carga evaluativa mediante una intervención local. No se realiza extracción exhaustiva de hechos atómicos ni contraste con fuentes externas. Tampoco se mide el sesgo por selección u omisión de acontecimientos, que exige una unidad de análisis mayor que la oración.

La distinción entre *realis* e *irrealis* motivó una etapa intermedia del diseño, pero no forma parte del sistema final. Por consiguiente, el resultado no puede describirse como un conjunto de eventos necesariamente ocurridos. La neutralidad, en sentido periodístico amplio, tampoco se establece con una coincidencia léxica o una decisión NLI. WNC aproxima la tarea mediante ediciones de Wikipedia; MBBMD proporciona marcas de manifestaciones de sesgo; XL-Sum proporciona noticias sobre las cuales se construyen referencias. Son tres aproximaciones que permiten observar dimensiones distintas, no tres mediciones intercambiables de un mismo atributo.

### 1.3. Preguntas de investigación y contribuciones

Se plantean cinco preguntas: (PI1) rendimiento nativo y transferencia de B1; (PI2) etiquetado supervisado frente a generación restringida; (PI3) borrado estricto frente a edición libre del mismo LLM; (PI4) etiquetado frente a edición libre; y (PI5) efecto del enrutamiento sobre el rescate integrado en español.

Las contribuciones del trabajo son:

1. La formulación y ejecución de un sistema modular que separa la detección de subjetividad, la edición y la auditoría. A y B utilizan una representación compartida de acciones conservar/borrar y una reconstrucción determinista que preserva el orden del original.
2. La implementación de un LLM que predice acciones discretas mediante restricciones aplicadas durante la decodificación, junto con una evaluación de la diferencia entre validez estructural y acierto en la localización del borrado.
3. Una comparación pareada de las tres estrategias sobre referencias paralelas en inglés y dos aproximaciones complementarias en español, con intervalos de confianza y análisis por compatibilidad con borrado.
4. Un protocolo de evaluación integrada con muestreo por ruta de B1, referencias *silver* validadas por un investigador y control de anclaje, que permite estudiar la propagación de errores y los límites de la transferencia.
5. La identificación de fenómenos que afectan la interpretación y la reproducibilidad de los resultados: el desplazamiento de acciones de B, la sensibilidad numérica de B1 al tamaño de lote, la tercera clase del test griego y la agregación no lineal de SARI.

No se afirma que la edición por etiquetado, la decodificación restringida ni NLI sean técnicas nuevas. El aporte es su combinación concreta, la comparación bajo una tarea de rescate y los hallazgos empíricos derivados de ella. El diseño no permite atribuir causalmente las diferencias a una sola propiedad de los modelos: A y B difieren tanto en arquitectura como en supervisión; B y C comparten el LLM, pero difieren en representación de salida, instrucciones y número de ejemplos.

## 2. Trabajo relacionado

### 2.1. Detección de subjetividad en noticias

La tradición de anotación de lenguaje subjetivo [2] distingue expresiones de estados privados, evaluaciones y opiniones. Al trasladar esta tarea a noticias, la dificultad no consiste únicamente en detectar palabras con polaridad, sino en decidir si la valoración pertenece al autor, a una fuente citada o al contenido reportado. Antici et al. [4] presentan NewsSD-ENG y pautas de anotación orientadas a una definición reproducible entre idiomas. Su análisis compara modelos monolingües, multilingües y escenarios de transferencia; el entrenamiento multilingüe aporta una base para la elección de un detector compartido. No obstante, las etiquetas de oración no indican qué fragmentos deberían modificarse.

Ruggeri et al. [3] amplían la evaluación mediante CheckThat! 2025 Task 1, que incorpora nueve idiomas y contempla escenarios en los cuales no hay ejemplos de entrenamiento del idioma objetivo. El benchmark es especialmente pertinente para este trabajo porque comparte la unidad de análisis y el dominio de B1. Al mismo tiempo, sus resultados dependen de los criterios de anotación y de la composición de las particiones. No hay evaluación nativa en español y la discrepancia entre anotadores documentada en el benchmark limita la interpretación de una etiqueta como propiedad inequívoca del texto.

Los sistemas participantes de 2025 permiten contextualizar la elección de mDeBERTa y los LLM. CEA-LIST (Elbouanani et al. [5]) estudia modelos de lenguaje como detectores de opinión y sesgo y compara enfoques con modelos ajustados y aprendizaje en contexto; obtuvo el primer lugar en árabe y polaco. TIFIN (Gurumurthy et al. [6]) explora configuraciones monolingües, multilingües y de transferencia, y encabeza la pista multilingüe. QU-NLP (Al-Smadi [7]) incorpora características adicionales y ajuste secuencial entre idiomas; lidera las pistas de inglés y rumano. SmolLab_SEU (Rahman et al. [8]) compara modelos especializados por idioma, multilingües y transferencia, y consigue el mejor resultado en alemán. XplaiNLP (Sahitaj et al. [9]) combina la exploración de transformers ajustados con inferencia basada en prompts y lidera la pista italiana. CSECU-Learners [10] y AI Wizards [11] aportan referencias para ucraniano y griego, respectivamente. Las posiciones se toman del cuadro oficial del benchmark y se contrastan en la sección 5.1.

Este conjunto de trabajos evidencia que no existe una configuración única dominante en todos los idiomas. El presente estudio no reproduce sus modelos ni busca sustituir el benchmark; emplea un único detector multilingüe para mantener constante el enrutamiento de los tres editores. Sus comparaciones con los equipos son externas, mientras que TF-IDF con regresión logística y la clase mayoritaria son referencias simples del propio protocolo.

### 2.2. Detección de lenguaje valorativo y neutralización

Pryzant et al. [12] formulan la neutralización automática del sesgo subjetivo y construyen WNC a partir de revisiones de Wikipedia. Sus sistemas de edición aprovechan información sobre la localización del sesgo y comparan la capacidad de modificar el lenguaje con la conservación del contenido. WNC aporta un objetivo paralelo: una oración inicial y una revisión que permite calcular operaciones de edición. Su principal limitación para este proyecto es el cambio de dominio; las convenciones de neutralidad de Wikipedia no coinciden necesariamente con las del periodismo. Además, una parte de las revisiones exige sustituciones que no son expresables mediante borrado.

Spinde et al. [13] introducen BABE, con anotación experta de sesgo a nivel de palabra y oración en noticias en inglés, y estudian supervisión distante para mejorar la detección. BABE es relevante porque proporciona evidencia sobre la utilidad de localizar expresiones dentro de una oración; sin embargo, una etiqueta de sesgo no equivale a una referencia de texto editado. El corpus se consideró en la propuesta inicial, pero no se incorporó al entrenamiento final.

Rodrigo-Ginés et al. [14] sistematizan diferentes manifestaciones del sesgo mediático. La distinción entre sesgos observables en el texto y sesgos dependientes del contexto resulta esencial: eliminar una expresión valorativa no recupera una fuente omitida ni corrige una agenda editorial. El corpus MBBMD de los mismos autores [15, 16] ofrece anotaciones en noticias españolas, incluyendo marcas locales. Se utiliza como aproximación de detección y localización en español, no como una referencia paralela de rescate. Su pertinencia se deriva precisamente de que aporta información que WNC no tiene: manifestaciones de sesgo en prensa en el idioma objetivo.

### 2.3. Edición como etiquetado y generación restringida

LaserTagger [17] reformula la generación de texto como predicción de etiquetas de edición sobre una entrada. Su separación entre decidir qué operaciones aplicar y realizar la salida reduce el espacio de generación frente a un modelo que produce todo el texto desde cero. FELIX [18] desarrolla esta familia de técnicas mediante etiquetado e inserción, ampliando el repertorio de transformaciones. Ambos antecedentes son pertinentes para A, aunque A no reproduce sus arquitecturas ni sus mecanismos de inserción: emplea solo las acciones K y D, sin sustitución ni reordenamiento. Así, se restringe la hipótesis a que parte de la carga valorativa puede separarse sin alterar los elementos restantes.

Una segunda línea controla la generación en tiempo de inferencia. Geng et al. [19] estudian la decodificación restringida por gramáticas para tareas estructuradas sin ajuste fino. Su enfoque distingue la conformidad formal de la calidad de la predicción. En este proyecto, B utiliza un mecanismo equivalente en propósito, pero específico de una máscara de edición: el vocabulario permitido depende del paso de generación y la salida textual se obtiene después mediante una reconstrucción determinista. El LLM no puede seleccionar libremente palabras nuevas para la oración editada. C, por contraste, conserva la capacidad de sustitución de un modelo generativo. Esta diferencia permite investigar el coste empírico de imponer restricciones, aunque el experimento no constituye una ablación pura de la gramática.

### 2.4. Evaluación y control semántico

SARI [20] evalúa operaciones de conservación, adición y eliminación respecto de una referencia, y EASSE [21] proporciona herramientas para aplicar métricas de edición. A diferencia de la similitud global, el análisis de operaciones permite distinguir cambios acertados de una copia casi íntegra. La coincidencia exacta y el F1 de unidades intervenidas complementan esta perspectiva. Ninguna de estas métricas sustituye una evaluación del significado: dos ediciones léxicamente distintas pueden ser igualmente válidas, y una edición que coincide con una referencia parcial puede omitir información necesaria.

BERTScore [22] aproxima similitud mediante representaciones contextuales; la pseudo-perplejidad de modelos enmascarados [23] puede aportar una señal sobre fluidez. La inferencia en lenguaje natural (NLI) ofrece una comprobación de compatibilidad entre proposiciones. En el sistema propuesto, estas técnicas tienen funciones diferenciadas: NLI participa en la auditoría junto con reglas deterministas, y las otras dos medidas son diagnósticos. No se entrenó un evaluador de preservación factual ni se validó su capacidad para detectar todas las clases de error.

## 3. Datos

### 3.1. Selección y adecuación al problema

Se evaluaron inicialmente 13 candidatos, según la Entrega 1. Se seleccionaron CheckThat! para la clasificación, WNC para el aprendizaje y evaluación de edición y MBBMD para la transferencia a prensa española. XL-Sum, inicialmente descartado por no tener etiquetas de subjetividad, se reincorporó para evaluar el flujo completo mediante referencias construidas específicamente. La selección respondió a la correspondencia entre etiquetas y objetivos experimentales, no solo al tamaño disponible.

Los candidatos no utilizados se pueden agrupar según el desajuste con la tarea: BABE carecía de referencias de reescritura y quedó fuera de la configuración final; ClaimBuster contiene afirmaciones de debates y anotaciones de interés para verificación, no subjetividad periodística; SemEval-2023 Task 3 trabaja con género, encuadres y persuasión; TAGFACT es un recurso de factualidad con un volumen reducido de noticias; CheckThat! Task 2 normaliza afirmaciones de publicaciones; NeuS/AllSides requiere grupos de documentos; FActScore y WiCE se orientan a hechos atómicos y subafirmaciones; y Spanish Fake News Corpus/FakeDeS proporciona etiquetas de veracidad, no de subjetividad. Esta revisión explica por qué no se combinan indiscriminadamente anotaciones de factualidad, sesgo y noticias falsas para aumentar el volumen de entrenamiento. El inventario de candidatos y licencias se conserva como antecedente, sin atribuir a datos descartados un papel en los experimentos finales.

**Tabla 1. Corpus efectivamente utilizados, particiones y finalidad.**

| Corpus | Idioma / dominio | Particiones y unidad | Uso en el proyecto |
|---|---|---|---|
| CheckThat! 2025 T1 | Cinco idiomas de desarrollo; cuatro adicionales en test; prensa | 6.418 train; 2.401 dev; 2.332 dev_test (2.319 después de excluir 13 solapamientos); 3.120 registros en 9 archivos de test | Ajuste de B1, selección de umbral y evaluación oficial |
| WNC, subconjunto de una palabra | Inglés; Wikipedia | 53.803 pares train; 700 dev; 1.000 test | Entrenamiento de A con 28.043 pares compatibles; selección de ejemplos de B/C en dev; evaluación de los editores |
| MBBMD v2 | Español; prensa | 1.231 train, 529 test y 588 control; 2.348 oraciones en total | Evaluación únicamente: 1.760 oraciones de train + test; se excluye control |
| XL-Sum, español | Español; BBC Mundo | 38.110 artículos train, 4.763 validación y 4.763 test en la copia empleada; 127.125 oraciones candidatas en test | Evaluación integrada en una muestra de 50 oraciones; referencias silver |

### 3.2. CheckThat!: distribución, particiones y preprocesamiento

B1 se entrena con oraciones en árabe, búlgaro, alemán, inglés e italiano. El test incluye, además, griego, polaco, rumano y ucraniano; estos cuatro idiomas no aparecen en el ajuste supervisado. La pista multilingüe constituye un archivo de evaluación adicional, no un décimo idioma. Los resultados por archivo no deben sumarse ni tratarse como nueve muestras independientes, dado que la pista multilingüe puede compartir ejemplos con las pistas por idioma.

La Figura 1 se construye a partir de los datos descargados. En el desarrollo hay 11.151 registros antes de descontar 13 solapamientos de dev_test; la suma posterior es 11.138. En test existen 3.120 registros oficiales, de los cuales 3.118 corresponden a las dos clases principales y dos son etiquetas Uncertain del archivo griego. Las cifras de la figura muestran OBJ y SUBJ y no deben confundirse con el universo de registros del evaluador oficial.

![Figura 1. Distribución de las clases principales en CheckThat!](figuras/F1_datos_checkthat.webp)

**Figura 1.** Distribución por idioma y clase de los archivos de desarrollo y prueba. Los recuentos del desarrollo corresponden a la unión bruta de particiones; el test ilustrado excluye dos etiquetas Uncertain. Fuente: analítica propia del proyecto, F1/E10.

La clase SUBJ es minoritaria en todos los idiomas representados en la figura. En desarrollo, su proporción se sitúa aproximadamente entre 25 % (italiano) y 44 % (búlgaro); en prueba se observa un mínimo de 16 % en griego y un máximo de 46 % en polaco. La proporción también cambia entre particiones, por ejemplo en árabe (43 % frente a 30 %) e italiano (25 % frente a 36 %). El macro-F1 reduce la dominancia de la clase mayoritaria en la evaluación, aunque no elimina la necesidad de analizar las métricas por clase ni resuelve por sí solo el cambio de distribución.

La exploración de longitudes realizada en train y dev, mediante recuento de palabras separadas por espacios, encontró distribuciones de longitud de OBJ y SUBJ que se solapan ampliamente. Se observaron diferencias entre idiomas: medianas de aproximadamente 15–16 palabras para búlgaro y alemán y de 26 para árabe en train. La longitud por sí sola no ofrece, por tanto, una separación clara entre las clases. Este resultado es descriptivo; no se entrenó un clasificador basado exclusivamente en longitud. Las figuras de longitud F1b–F1d se reportan en el notebook (celda 1.4b), pero no se incluyen aquí porque no se suministraron junto con F1–F7.

### 3.3. WNC: referencias paralelas y compatibilidad con borrado

WNC permite observar tanto la entrada como una edición realizada por usuarios de Wikipedia. Se emplea el subconjunto oficial de una palabra, de 55.503 pares, no el corpus completo de 181.496 pares descrito en la publicación. El nombre del subconjunto no implica que toda referencia pueda reconstruirse borrando una unidad: una revisión puede sustituir una palabra. Se define la compatibilidad con borrado comprobando si la referencia puede obtenerse manteniendo el orden de unidades de la entrada, conforme a las reglas de normalización y alineación del protocolo.

De los 53.803 pares de entrenamiento, se retienen 28.043 para A después de seleccionar pares compatibles y aplicar exclusiones por ambigüedad y solapamiento. Representan aproximadamente el 52,1 % del train original; ese porcentaje no es una tasa pura de compatibilidad, porque incorpora otros filtros. La máscara de supervisión de A se deriva de la alineación entre las dos versiones. B y C reciben ejemplos de dev, no el conjunto de entrenamiento completo. Se evalúan todos los pares de test y se analiza separadamente el subconjunto compatible con borrado, con 503 identificadores en las comparaciones pareadas. El subconjunto no compatible permite observar cuánto pueden hacer los editores cuando la referencia no pertenece al espacio de salidas de A y B.

La mediana de longitud observada en train de WNC es de 24 palabras y el percentil 95 es de 53. En MBBMD las cifras correspondientes son 30 y 60. Es una diferencia de composición que acompaña el cambio de idioma y dominio; no permite identificar cuál de esos factores causa las pérdidas de rendimiento.

### 3.4. MBBMD: evaluación por marcas

MBBMD v2 contiene anotaciones sobre 100 artículos de prensa española. La versión utilizada establece particiones de entrenamiento, prueba y control; en este proyecto ninguna se utiliza para ajustar los modelos. Se evalúa la unión de train y test, 1.760 oraciones, que no incorpora el conjunto de control. Se conserva también una lectura separada del test publicado para B1.

Se define un objetivo principal que agrupa lenguaje cargado y adjetivos subjetivos: 49 marcas en 41 oraciones del universo evaluado. Las marcas se proyectan sobre las mismas unidades léxicas utilizadas por los editores. El objetivo complementario amplía el conjunto de manifestaciones para medir sensibilidad del detector a otra definición operativa (las categorías exactas de esta ampliación deben cotejarse con la configuración D12f antes de la entrega). La escasez del objetivo principal (41/1.760, aproximadamente 2,3 % de oraciones) es relevante para interpretar la precisión y los intervalos de confianza. No se considera que una unidad sin marca sea necesariamente neutral ni que toda unidad marcada pueda suprimirse sin alterar el significado.

### 3.5. XL-Sum: evaluación integrada en español

XL-Sum [24] proporciona artículos y resúmenes, pero estos últimos no se utilizan como objetivos de edición de oraciones. Se emplean los textos de BBC Mundo en español y se realiza limpieza y segmentación con SaT (*Segment Any Text*) [25]. La exploración de train reporta una mediana de 771 palabras por artículo y un percentil 95 de 1.910; la segmentación permite convertir artículos extensos en las entradas individuales que requiere B1.

Las 127.125 oraciones candidatas de test se dividen según la predicción de B1: 106.002 OBJ (83,4 %) y 21.123 SUBJ (16,6 %). Se seleccionan con semilla 25 oraciones por estrato, como máximo una por artículo y grupo de noticia, para evaluar ambas rutas. Una muestra aleatoria simple de 50 incluiría en promedio unas ocho oraciones SUBJ según esas proporciones, insuficientes para una comparación exploratoria de los editores. El balance de 25/25 se establece por predicción del modelo, no por anotación humana, y no estima directamente la distribución poblacional de subjetividad. Las estimaciones agregadas ponderan cada estrato mediante su tamaño poblacional.

### 3.6. Procedencia, licencias y control de contaminación

| Recurso | Procedencia de la versión empleada | Licencia registrada |
|---|---|---|
| CheckThat! | [Repositorio oficial](https://gitlab.com/checkthat_lab/clef2025-checkthat-lab), revisión `ca6c69e07e2331f59772c0f1cfe7c2b8bf12a8a1`; copia HF AIWizards `3679c9f6` | CC BY-NC-SA 4.0, archivos de licencia identificados en carpetas de los cinco idiomas de desarrollo |
| WNC | `bias_data.zip`, espejo enlazado desde [rpryzant/neutralizing-bias](https://github.com/rpryzant/neutralizing-bias) | MIT declarada en el repositorio; no equivale automáticamente a licencia de las revisiones originales de Wikipedia |
| MBBMD | [Zenodo, v2.0.0](https://doi.org/10.5281/zenodo.19160881) | CC BY 4.0 |
| XL-Sum | [csebuetnlp/xlsum](https://huggingface.co/datasets/csebuetnlp/xlsum), revisión `30fece425f9a3866e04321773ca7a80056d55ca6`, español | CC BY-NC-SA 4.0 |

Las licencias registradas reemplazan los estados «por confirmar» de los recursos efectivamente empleados en la propuesta. Antes de redistribuir un archivo consolidado debe comprobarse el alcance de cada licencia, en particular la de los textos de WNC y la cobertura de todas las particiones de CheckThat!, y conservarse las atribuciones y restricciones pertinentes. El acceso público no implica autorización ilimitada de reutilización. Las licencias de candidatos descartados no condicionan los resultados obtenidos con los cuatro corpus seleccionados.

Se separaron las particiones para ajuste y evaluación: los umbrales, formatos y número de ejemplos se seleccionaron en desarrollo. Se excluyeron solapamientos identificados en WNC y en dev_test de CheckThat!. Las predicciones de test se congelaron y las referencias de XL-Sum se definieron sin usar las salidas de los editores. Este procedimiento reduce la contaminación atribuible a la ejecución del proyecto, aunque no descarta que textos de Wikipedia o de prensa hayan aparecido en el preentrenamiento de los modelos de pesos abiertos.

## 4. Metodología

### 4.1. Arquitectura del sistema y definición de las salidas

La Figura 2 presenta la arquitectura evaluada. Dada una oración X, B1 produce una decisión OBJ/SUBJ. Las oraciones OBJ se copian y las SUBJ se envían a una de tres estrategias alternativas, A, B o C, cuya comparación emplea la misma decisión de B1. No son tres pasos sucesivos. B5 audita la salida correspondiente sin volver a escribirla. La segmentación antecede al flujo mostrado. Para aislar el rendimiento de los editores, en WNC y MBBMD estos se ejecutan directamente, sin selección previa de B1; solo XL-Sum evalúa el sistema integrado.

![Figura 2. Arquitectura del sistema](figuras/F2_flujo.webp)

**Figura 2.** B1 fija la ruta; A, B y C son alternativas sobre la misma entrada; la auditoría B5 controla las ediciones. Fuente: elaboración del proyecto, F2/E10.

Sea X una secuencia ordenada de n unidades léxicas (u₁, …, uₙ). A y B producen una máscara m ∈ {K,D}ⁿ, donde K conserva una unidad y D la elimina. El reconstructor R toma únicamente las unidades con K, junto con su espacio precedente en el original (regla R1). Por construcción, toda salida válida Y=R(X,m) es una subsecuencia ordenada de unidades completas de X. No se permiten inserciones, sustituciones ni permutaciones. Los offsets de las unidades permiten rastrear una edición hasta sus posiciones originales. Si la eliminación de un signo produce una unión indebida entre dos palabras, se registra un fallo de reconstrucción, en lugar de añadir caracteres para repararla (D25). La garantía se refiere a salidas válidas; no obliga al modelo a generar una máscara correcta ni impide la pérdida de contenido semántico.

C produce una oración mediante generación libre condicionada a la instrucción de edición mínima. Puede utilizar unidades que no estaban presentes en X. Todos los editores pueden producir copia (INTACT), texto modificado (EDITED), salida vacía (EMPTY) o fallo (FAILED). La salida vacía válida no es equivalente a un fallo ni a un rechazo del auditor: representa una decisión de no conservar contenido. Se registra por separado para impedir que las diferentes causas de ausencia de texto se confundan.

### 4.2. Configuración experimental

| componente               | modelo                                            | configuración                                                                                                                                                 | datos                                           |
|:-------------------------|:--------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------|
| B1 (detección)           | microsoft/mdeberta-v3-base @ a048466              | clasificación de secuencias; lr 2e-05, lote 16, hasta 8 épocas (mejor: 3); umbral 0,50 (D12e)                                                                 | CheckThat! train; selección con dev             |
| A (borrado por unidades) | microsoft/mdeberta-v3-base @ a048466              | clasificación de tokens K/D; lr 2e-05, lote 32, 5 épocas (mejor: 4); τ = 0,59                                                                                 | WNC train compatible con borrado; τ con WNC dev |
| B (LLM, solo borrar)     | Qwen/Qwen2.5-7B-Instruct @ a09a354 (bfloat16)     | decodificación restringida a K/D por unidad; greedy, lote 1; 8 ejemplos (k elegido en dev)                                                                    | ejemplos de WNC dev (dev_fewshot)               |
| C (LLM, edición mínima)  | Qwen/Qwen2.5-7B-Instruct @ a09a354 (bfloat16)     | reescritura mínima libre; greedy, lote 1; 16 ejemplos (k elegido en dev)                                                                                      | ejemplos de WNC dev (dev_fewshot)               |
| B5 (auditoría)           | MoritzLaurer/mDeBERTa-v3-base-mnli-xnli @ 8adb042 | estructura → negación (léxico cerrado) → NLI X→Y por argmax: entailment PASS, contradiction REJECT, neutral UNCERTAIN; BERTScore y PPPL solo como diagnóstico | sin entrenamiento (congelado en E08)            |

**Tabla 2.** Modelos, revisiones y configuración empleada (T2). Se selecciona una configuración y una semilla de ejecución (38). Se utiliza un único modelo base para B1 y A, pero se ajustan pesos separados y cabezas distintas. Los sistemas B/C utilizan el mismo checkpoint de Qwen; no se ajustan sus pesos. B5 utiliza un checkpoint NLI separado y congelado.

#### B1: clasificación binaria de subjetividad

B1 emplea `microsoft/mdeberta-v3-base` [26] para clasificación de secuencias. Se realiza ajuste supervisado con CheckThat! train, tasa de aprendizaje de 2×10⁻⁵, lote de 16 y hasta ocho épocas. Se selecciona el checkpoint de la tercera época por macro-F1 de dev. La regla de decisión es SUBJ cuando el score de esa clase alcanza el umbral seleccionado en dev (0,50); de lo contrario OBJ. El macro-F1 de desarrollo fue 0,748, frente a 0,717 en dev_test; optimizar el umbral no produjo una mejora frente a 0,50 en ese segundo conjunto. Se utiliza fp32 en la inferencia final, después de observar sensibilidad al tamaño del lote en bf16. No se afirma calibración probabilística a partir de la mera selección de umbral.

Los baselines internos son clase mayoritaria y un clasificador de regresión logística sobre TF-IDF de caracteres, ajustados solo con train. El primero proporciona una referencia sin aprendizaje de características textuales y el segundo una referencia discriminativa sin embeddings contextuales. Los resultados comparativos detallados disponibles corresponden a TF-IDF; la tabla oficial de CheckThat! aporta un baseline externo distinto. XLM-R, que se contempló en el diseño, no se entrenó como comparador adicional en la ejecución final.

#### A: etiquetado supervisado de unidades para borrado

A utiliza mDeBERTa-v3-base con una cabeza de clasificación de tokens. Cada unidad léxica puede corresponder a varios subtokens del tokenizer del modelo; se asigna la etiqueta de supervisión al primer subtoken y se reconstruye el resultado sobre las unidades originales. Con ello se evita que una decisión D elimine arbitrariamente solo una parte de una palabra. El entrenamiento emplea los 28.043 pares filtrados de WNC, lote de 32, tasa de aprendizaje de 2×10⁻⁵ y cinco épocas; se selecciona la cuarta. El desbalance entre conservar y borrar se aborda con el umbral τ sobre P(D), sin ponderar la pérdida. τ=0,59 maximiza el criterio de desarrollo documentado (edit-F1 0,663). Las decisiones sobre todas las unidades se obtienen mediante el encoder; no se genera una secuencia de texto de manera autorregresiva. Para español se reutiliza directamente el modelo ajustado en inglés.

#### B: LLM con decodificación restringida a borrado

B usa `Qwen/Qwen2.5-7B-Instruct` [27] en bf16, decodificación greedy y lote 1. La instrucción presenta X como unidades numeradas y solicita una acción por unidad. Un `LogitsProcessor` enmascara los tokens que no están permitidos en cada paso de la plantilla. En una posición de acción solo pueden seleccionarse los tokens que representan « K» y « D»; las posiciones de formato se fuerzan y, tras las n acciones, solo se permite el fin de secuencia. Formalmente, para un conjunto de tokens permitidos Sₜ, el logit transformado z′ₜ(v)=zₜ(v) si v∈Sₜ y −∞ en otro caso. La elección greedy se realiza sobre estos logits. La plantilla no permite elegir una acción adicional, omitir una posición ni insertar palabras en la salida reconstruida.

El sistema valida posteriormente los tokens obtenidos: longitud, correspondencia de cada paso con su tipo, ausencia de logits no finitos en las posiciones requeridas y finalización válida. Las violaciones se registran como FAILED sin regenerar o reparar. Este control hace observable un error de formato y evita confundir una edición arreglada externamente con el resultado original. En la prueba de concepto de desarrollo (E04), se registraron 170 generaciones con estructura válida y cero fallos de reconstrucción. La repetición de la pasada produjo resultados idénticos. La plantilla sin índices en la salida se seleccionó tras observar que era 3,4 veces más rápida que la variante con índices y se aproximaba más a las referencias en desarrollo. Esas observaciones no prueban que el modelo mantenga una correspondencia semántica correcta entre índices y acciones.

#### C: LLM con edición mínima libre

C mantiene el checkpoint y las condiciones generales de inferencia de B, pero genera directamente la oración revisada. El prompt solicita conservar la lengua original y modificar lo mínimo, permitiendo sustitución. El formato obliga a iniciar con `Rewritten:` y a finalizar con el token de fin de turno; `[EMPTY]` identifica una salida vacía. Las violaciones se contabilizan como FAILED. C recibe ejemplos en inglés del mismo conjunto de desarrollo que B, aunque el número final de ejemplos difiere. El propósito de C es evaluar una alternativa con mayor libertad expresiva y no una cota superior teórica de rendimiento: un modelo libre puede producir ediciones incorrectas incluso cuando existe una solución admisible.

#### B5: auditoría y doble contabilidad

B5 utiliza `MoritzLaurer/mDeBERTa-v3-base-mnli-xnli` [28], sin ajuste para este proyecto. Las ediciones pasan por comprobaciones de estructura, negación y NLI. En A y B la estructura exige la propiedad de subsecuencia. Una regla basada en un léxico cerrado identifica cambios que afectan únicamente una negación y los rechaza. Para NLI, la oración original X es la premisa y Y la hipótesis; se utiliza la clase de máxima puntuación: implicación → PASS, contradicción → REJECT, neutral → UNCERTAIN. BERTScore y pseudo-perplejidad se registran como diagnósticos, no como condiciones de aceptación.

B5 es independiente del detector en el sentido de que no reutiliza la decisión de B1 como criterio de aceptación. No se presupone independencia estadística de los errores. Su salida no certifica neutralidad, veracidad ni preservación completa. Si X afirma p y q, una Y que solo afirma p puede estar implicada por X y perder q. En particular, una inferencia unidireccional no comprueba que toda la información factual del original siga presente.

Se mantienen dos pistas. `y_raw` contiene la salida original del editor y constituye la evaluación principal; `y_audited` excluye las ediciones rechazadas o inciertas, sin reemplazarlas por una copia que pudiera ocultar el error. La cobertura de la segunda pista se informa junto con su rendimiento para que la abstención no se interprete como una mejora automática. Las oraciones de la ruta OBJ conservan X sin intervención del editor.

### 4.3. Selección de hiperparámetros y disciplina experimental

Los hiperparámetros ajustables se fijaron en desarrollo. Para los LLM se probaron k∈{4,8,16} ejemplos y se eligió el mejor SARI de dev, con preferencia por el menor k ante empate. El protocolo seleccionó k=8 para B y k=16 para C.

| k | B: SARI dev | C: SARI dev |
|---:|---:|---:|
| 4 | 36,2 | 46,1 |
| 8 | 42,9 | 47,9 |
| 16 | 41,8 | 48,3 |

**Tabla 3.** Selección de ejemplos en desarrollo (E07). No son resultados de test ni intervalos de confianza.

Los formatos de salida, la tokenización, los criterios de evaluación y el diagnóstico posicional D26 se definieron antes de la ejecución oficial de test. Esta última se realizó en E09 con artefactos congelados y se analizó en E10. El uso de un único conjunto de hiperparámetros y una semilla limita la capacidad de medir variabilidad del entrenamiento. La comparación de estrategias tampoco iguala el volumen de supervisión: A dispone de miles de pares anotados, mientras B y C aprenden la tarea mediante ejemplos en contexto. Esta asimetría es parte del diseño y debe incluirse en cualquier interpretación de eficiencia y calidad.

### 4.4. Protocolo de evaluación

**Detección.** Se aplica el evaluador oficial de CheckThat! por archivo. Para una clase c, F1c=2PcRc/(Pc+Rc), donde P y R representan precisión y exhaustividad. El macro-F1 promedia las clases presentes según la implementación oficial. En el archivo griego el universo incluye una tercera clase Uncertain. Se informa también el F1 de detección de oraciones con marcas principales o complementarias en MBBMD; este F1 positivo no debe compararse directamente con el macro-F1 binario de CheckThat!.

**Edición con referencia.** Se emplea identidad (Y=X) como baseline de rescate: conserva todo el contenido y no elimina ninguna valoración. SARI compara los n-gramas conservados, añadidos y eliminados frente a la referencia, con una escala de 0–100. El protocolo congelado del proyecto indica F1 para ADD y KEEP y precisión para DELETE; se emplea la implementación de EASSE con revisión fijada. Se define edit-F1 a partir de las unidades intervenidas por el sistema y las unidades intervenidas por la referencia; permite evaluar la localización, además de la similitud de salida. La coincidencia exacta (EM) mide igualdad después de la normalización; Token-F1 complementa las métricas de edición con el solapamiento de tokens de salida. Un score alto de similitud puede deberse a texto compartido y no a la corrección de la intervención, por lo que se interpretan conjuntamente. Los valores de Token-F1 no se reproducen aquí cuando no están presentes en las tablas suministradas.

**MBBMD.** Sean M las unidades originales marcadas y E las unidades originales intervenidas por el sistema. Se calcula cobertura de marcas |E∩M|/|M|, precisión proxy |E∩M|/|E| y proporción de unidades no marcadas intervenidas |E\M|/|U\M|, donde U es el universo de unidades originales. Se reporta además el porcentaje de oraciones intervenidas. Son medidas de coincidencia con las marcas disponibles, no de precisión y recall de una neutralización completa. Las inserciones de C y los cambios exclusivamente de mayúsculas se contabilizan aparte en el análisis D19. Las fórmulas se fijaron antes de generar las salidas de test.

**Estados y comparaciones.** Las tasas INTACT, EDITED, EMPTY y FAILED usan todas las entradas como denominador. Para diferencias pareadas se utilizan los identificadores con salida de ambos sistemas. Ello evita comparar dos subconjuntos distintos, pero una ausencia de salida puede afectar la representatividad de la comparación; por eso se informa el número de pares y se conservan las tasas de fallos. No se imputan resultados no disponibles.

### 4.5. Referencias silver y control de anclaje en XL-Sum

El sistema integrado necesita una referencia de edición para cada oración; XL-Sum no dispone de ella. Se construyeron 50 referencias híbridas, con asistencia de un LLM y validación del investigador (CM02). Primero, el investigador respondió sin propuestas a dos preguntas: si existía contenido factual reportado y si existía valoración del autor. A continuación, un subagente de Claude, distinto de Qwen, propuso marcas y una versión libre mediante un prompt congelado. El agente no conocía las decisiones humanas y su coincidencia en T2 fue de 55,8 % según el registro del proyecto. El investigador aceptó o rechazó las propuestas y añadió marcas omitidas; de ocho marcas sugeridas, aceptó siete, rechazó una y añadió 28. La discrepancia evidencia que la propuesta automática no se tomó como referencia por defecto.

Se verificó si el borrado bastaba para una edición válida. Entre los 20 casos que requerían una intervención no vacía, 13 podían resolverse por borrado y siete requerían sustitución según la referencia. De estos últimos, cinco se resolvieron mediante propuestas de una segunda ronda validadas por el investigador y dos mediante versiones escritas por él. El resultado total incluyó 23 oraciones sin intervención, 13 con borrado suficiente, siete con sustitución y siete con salida vacía. El procedimiento preserva explícitamente la posibilidad de que no haya contenido que rescatar.

Para medir un posible efecto de anclaje, en diez oraciones se realizaron marcas humanas antes de observar propuestas del agente. El F1 de unidades marcadas entre este control y la referencia final fue 0,73; frente a la propuesta del agente fue 0,211. Las proporciones de unidades borradas en el control y la referencia final fueron 10,7 % y 10,4 %. El resultado sugiere que la referencia final se aproxima más al juicio humano inicial que a las propuestas automáticas en ese subconjunto. No demuestra ausencia de sesgo: el control es pequeño, procede del mismo investigador y no mide acuerdo interanotador ni una evaluación ciega posterior de las salidas de A/B/C.

Las referencias se identifican como `hybrid_llm_validated` o *silver* validadas. No constituyen un gold standard independiente. La anotación de noticias colombianas y la evaluación humana comparativa de la preservación del significado, sugeridas en la revisión docente, no se ejecutaron.

### 4.6. Inferencia estadística

Se calcularon intervalos de confianza (IC) percentiles al 95 % por bootstrap, con 10.000 réplicas y semilla 38 [29]. En las comparaciones pareadas se remuestrean las mismas unidades para ambos sistemas y se calcula la diferencia en cada réplica. WNC utiliza el ejemplo como unidad de remuestreo; MBBMD utiliza el artículo, evitando asumir independencia de todas sus oraciones; CheckThat! utiliza la oración porque no se dispone de identificadores de artículo; XL-Sum utiliza el grupo de noticia dentro de cada estrato. En el último caso, una estimación agregada debe considerar las proporciones poblacionales de las rutas.

Para métricas lineales, la estimación estratificada es θ̂=Σh Wh θ̂h, con Wh=Nh/N. Para las métricas no lineales de edición se distinguen la aplicación de la métrica a estadísticas suficientes combinadas y la media ponderada de métricas calculadas por estrato. Los IC reflejan la incertidumbre de muestreo bajo el protocolo, condicionada a modelos, referencias y predicciones fijas; no incluyen variación por semillas de entrenamiento, error de anotación o incertidumbre sobre el dominio objetivo. Las múltiples comparaciones no se corrigen de forma conjunta. Por ello se utiliza la exclusión de cero de un IC pareado como evidencia puntual, no como control de error familiar ni como prueba de superioridad universal.

## 5. Resultados

### 5.1. Detección de subjetividad: CheckThat! 2025 (PI1)

B1 obtiene macro-F1 de 0,699 [0,678; 0,721] en la pista multilingüe. Frente al baseline interno TF-IDF (0,510 [0,488; 0,532]), la diferencia pareada es 0,190 [0,160; 0,219]. Se observa una mejora puntual en los nueve archivos, aunque el IC de la diferencia en ucraniano incluye cero. La Tabla 4 presenta la comparación con el baseline interno, el baseline oficial y los líderes de la competencia. Las cifras externas se refieren al mismo evaluador y archivo, pero no a un entrenamiento idéntico.


| Archivo | B1 macro-F1 [IC 95 %] | TF-IDF [IC 95 %] | Baseline oficial | Líder oficial (score) | Posición hipotética |
|---|---|---|---:|---|---:|
| Árabe | 0,643 [0,611; 0,673] | 0,525 [0,494; 0,557] | 0,5133 | CEA-LIST (0,6884) | 2/13 |
| Alemán | 0,775 [0,726; 0,820] | 0,557 [0,500; 0,612] | 0,6960 | SmolLab_SEU (0,8520) | 4/15 |
| Inglés | 0,726 [0,672; 0,778] | 0,460 [0,414; 0,511] | 0,5370 | QU-NLP (0,8052) | 10/23 |
| Italiano | 0,762 [0,712; 0,809] | 0,426 [0,388; 0,469] | 0,6941 | XplaiNLP (0,8104) | 5/14 |
| Multilingüe | 0,699 [0,678; 0,721] | 0,510 [0,488; 0,532] | 0,6390 | TIFIN INDIA (0,7550) | 7/14 |
| Griego* | 0,516 [0,475; 0,554] | 0,286 [0,268; 0,310] | 0,4159 | AI Wizards (0,5067) | 1/14 |
| Polaco* | 0,623 [0,570; 0,676] | 0,358 [0,334; 0,384] | 0,5719 | CEA-LIST (0,6922) | 6/14 |
| Rumano* | 0,753 [0,687; 0,815] | 0,426 [0,406; 0,445] | 0,6461 | QU-NLP (0,8126) | 7/14 |
| Ucraniano* | 0,584 [0,525; 0,642] | 0,505 [0,448; 0,565] | 0,6296 | CSECU-Learners (0,6424) | 10/14 |

**Tabla 4.** B1 frente a las referencias de CheckThat! 2025. *Idiomas no vistos durante el ajuste supervisado de B1. Posiciones hipotéticas transcritas del protocolo E10; no son resultados de participación en el concurso. Los scores externos no tienen IC disponibles en los materiales del proyecto. Fuente: E10 `checkthat.csv` y `checkthat_literatura.csv`, cuadro oficial [3].*

![Figura 3. B1 frente a referencias internas y externas](figuras/F3_b1_checkthat.webp)

**Figura 3.** Macro-F1 por archivo, con IC de B1 y scores de los comparadores. La línea horizontal separa los cuatro idiomas no vistos en el entrenamiento. Los puntos de referencia externos se muestran sin intervalos. Fuente: F3/E10.

B1 supera al baseline oficial y a la mediana de los equipos en ocho de nueve archivos; la excepción es ucraniano. En griego su score puntual es superior al primer lugar oficial (0,516 frente a 0,5067), y en árabe quedaría segundo según la tabla comparativa. Estos resultados permiten situar al detector dentro del rango competitivo del benchmark, pero no establecer superioridad estadística respecto de los participantes: sus predicciones no se utilizaron para construir diferencias pareadas y su protocolo de entrenamiento puede incluir datos o modelos adicionales.

**El caso griego.** Dos registros del gold contienen Uncertain. B1 es binario y, por tanto, su F1 para esa clase es cero. El macro-F1 oficial promedia las tres clases, lo cual explica que la cifra sea inferior a la obtenida al excluir Uncertain: 0,780 [0,717; 0,837] sobre el problema binario. El baseline oficial reproducido es 0,4159 en tres clases y 0,6238 en dos. La primera escala es la pertinente para la comparación oficial. Durante el análisis se detectó un problema con el bootstrap: si una réplica omitía las dos instancias de Uncertain, el evaluador pasaba de tres a dos clases. El intervalo inicial [0,474; 0,806] mezclaba, por tanto, valores calculados sobre dos definiciones de la métrica. El protocolo final conserva ambas instancias en cada réplica, y obtiene [0,475; 0,554]. Este es un IC condicionado a la presencia de la tercera clase, no un estimador de su frecuencia poblacional. La corrección mantiene la definición de la métrica constante y evita interpretar un cambio de denominador como variabilidad del modelo.

Los resultados en idiomas no vistos muestran una transferencia heterogénea: el rumano alcanza 0,753 y el polaco 0,623, mientras que el ucraniano obtiene 0,584 y el griego 0,516 en la escala oficial. La ausencia de entrenamiento en el idioma no implica que el idioma sea desconocido para el modelo preentrenado. Tampoco permite inferir que un resultado similar se obtendrá en español, dado que los datos de evaluación disponibles allí no reproducen las mismas etiquetas.

### 5.2. Rescate en WNC (PI2–PI4)

La evaluación directa de los editores en WNC muestra diferencias consistentes en favor de A. Sobre los 1.000 pares de test, el etiquetador supervisado obtiene 67,1 de SARI y 0,640 de edit-F1; ambos LLM superan a la identidad en SARI, pero quedan por debajo de A. La edición libre C obtiene mayor edit-F1 y coincidencia exacta que B.

| Sistema | SARI [IC 95 %] | edit-F1 [IC 95 %] | EM [IC 95 %] |
|---|---|---|---|
| Identidad | 31,8 [31,8; 31,9] | 0,000 [0,000; 0,000] | No disponible en resumen |
| A | 67,1 [65,4; 68,8] | 0,640 [0,610; 0,670] | 0,439 [0,408; 0,471] |
| B | 42,5 [40,9; 44,3] | 0,089 [0,069; 0,110] | 0,029 [0,019; 0,040] |
| C | 47,5 [45,9; 49,1] | 0,317 [0,289; 0,345] | 0,170 [0,147; 0,194] |

**Tabla 5.** Métricas de rescate directo en WNC test, pista `y_raw`. Fuente: T3 y E10 `wnc.csv` (incluida la hoja de cifras para EM). La ausencia de EM de identidad en los archivos de síntesis no se sustituye por un valor inferido.

![Figura 4. Resultados del rescate en WNC](figuras/F4_wnc.webp)

**Figura 4.** SARI y edit-F1 para el test completo y el subconjunto compatible con borrado. Los marcadores huecos corresponden a este último. IC bootstrap al 95 %. Fuente: F4/E10.

La comparación pareada cuantifica la ventaja de A: respecto de B, 24,6 puntos SARI [22,3; 26,8] y 0,551 de edit-F1 [0,517; 0,584]; respecto de C, 19,6 [17,7; 21,5] y 0,322 [0,288; 0,355], respectivamente. C supera a B por 4,9 puntos SARI y 0,228 de edit-F1, con IC de las diferencias que excluyen cero. La dirección de las diferencias es estable en las métricas principales, aunque estas no miden por sí solas toda la preservación semántica.

| Sistema | SARI compatible | edit-F1 compatible | SARI no compatible | edit-F1 no compatible |
|---|---|---|---|---|
| Identidad | 31,9 [31,8; 31,9] | 0,000 [0,000; 0,000] | 31,8 [31,7; 31,9] | 0,000 [0,000; 0,000] |
| A | 92,8 [89,4; 95,5] | 0,899 [0,873; 0,924] | 47,4 [45,6; 49,2] | 0,334 [0,290; 0,378] |
| B | 48,7 [44,0; 53,6] | 0,116 [0,084; 0,151] | 39,1 [37,5; 41,1] | 0,062 [0,038; 0,086] |
| C | 55,2 [52,7; 57,8] | 0,434 [0,391; 0,479] | 39,4 [37,9; 41,0] | 0,176 [0,144; 0,209] |

**Tabla 6.** Rendimiento desagregado por compatibilidad de la referencia con el borrado. Fuente: E10 `wnc.csv`. La compatibilidad se define respecto de la referencia disponible; no establece que no existan otras ediciones válidas.

El resultado de A en las referencias compatibles es coherente con su entrenamiento especializado. El SARI aumenta a 92,8 y el edit-F1 a 0,899. La diferencia pareada en SARI entre A y B asciende a 44,1 puntos [38,5; 49,7]. La restricción compartida por A y B no explica por sí sola el éxito: ambos tienen el mismo tipo de salida admisible, pero el etiquetador aprende la localización a partir de 28.043 pares y el LLM predice acciones con ocho ejemplos. La diferencia permite descartar que imponer la subsecuencia sea suficiente para resolver la tarea.

En los pares no compatibles con borrado, A obtiene 47,4 de SARI, todavía por encima de B y C en estimación puntual. Esto no significa que A sea capaz de reproducir una sustitución: el score reconoce coincidencias parciales en las operaciones de edición. C tiene capacidad de representar referencias incompatibles con borrado, pero en esta configuración no la convierte en una ventaja observada sobre A. La pertenencia de la referencia al espacio de salidas es una condición de representabilidad, no una garantía de que un modelo encuentre esa salida.

**Propensión a intervenir.** A modifica 810 de 1.000 entradas (81,0 % [78,5; 83,4]), B 244 (24,4 % [21,7; 27,1]) y C 726 (72,6 % [69,9; 75,3]). B deja intactas 753 entradas (75,3 %), produce tres vacías y no registra fallos; A deja intactas 189 y registra un fallo, sin salidas vacías; C deja intactas 274, sin vacíos ni fallos. Las comparaciones A−B y A−C utilizan 999 IDs y B−C utiliza 1.000. Esta separación entre modificación, vacío y fallo permite interpretar la escasa intervención de B como comportamiento del sistema, no como un problema de formato oculto por regeneraciones.

### 5.3. Transferencia al español: MBBMD

**Detector.** El F1 de B1 para detectar oraciones con marcas principales es 0,128 [0,076; 0,173] en el universo de 1.760 oraciones, con precisión 0,073 y recall 0,512. Con el objetivo complementario el F1 aumenta a 0,332. En el test publicado por separado, las cifras son 0,153 y 0,360, respectivamente. La Tabla 7 presenta las medidas completas para distinguir las pérdidas de precisión de las de exhaustividad.

| Universo / objetivo | Precisión [IC 95 %] | Recall [IC 95 %] | F1 [IC 95 %] |
|---|---|---|---|
| Train + test, principal | 0,073 [0,043; 0,102] | 0,512 [0,333; 0,674] | 0,128 [0,076; 0,173] |
| Train + test, complementario | 0,229 [0,153; 0,290] | 0,600 [0,450; 0,709] | 0,332 [0,231; 0,404] |
| Solo test, principal | 0,087 [0,037; 0,119] | 0,647 [0,300; 0,857] | 0,153 [0,065; 0,206] |
| Solo test, complementario | 0,244 [0,115; 0,342] | 0,689 [0,391; 0,846] | 0,360 [0,178; 0,478] |

**Tabla 7.** B1 frente a anotaciones de MBBMD. F1 de la clase positiva del proxy, no macro-F1 oficial de CheckThat!. Fuente: E10 `b1_mbbmd.csv`.

La baja precisión observada significa que muchas predicciones SUBJ no coinciden con las marcas seleccionadas. No se puede atribuir todo el desacuerdo a errores de transferencia lingüística: las etiquetas de origen expresan subjetividad del autor, las de destino representan manifestaciones específicas de sesgo y la clase positiva principal tiene baja prevalencia. La mejora al ampliar el objetivo complementario confirma que la definición de la etiqueta afecta el resultado, sin demostrar cuál representa mejor la subjetividad en español.

**Editores.** La evaluación directa mide cobertura de las unidades marcadas y proporción de unidades no marcadas intervenidas. A cubre el 26,4 % de las unidades marcadas; B el 1,9 % y C el 17,0 %. C modifica una proporción mayor de unidades sin marca (4,68 %), frente al 1,31 % de A y B. El proxy de precisión es bajo para los tres modelos; no debe ocultarse, aunque su interpretación esté limitada por las marcas parciales de MBBMD.

| Sistema | Cobertura [IC 95 %] | Precisión proxy [IC 95 %] | Fuera de marcas (% unidades) [IC 95 %] | Oraciones intervenidas (%) [IC 95 %] |
|---|---|---|---|---|
| A | 0,264 [0,148; 0,404] | 0,019 [0,009; 0,030] | 1,31 [1,19; 1,42] | 42,8 [40,2; 45,6] |
| B | 0,019 [0,000; 0,056] | 0,001 [0,000; 0,005] | 1,31 [0,87; 1,80] | 12,8 [10,8; 14,9] |
| C | 0,170 [0,054; 0,308] | 0,003 [0,001; 0,006] | 4,68 [3,90; 5,56] | 50,1 [47,0; 53,3] |

**Tabla 8.** Evaluación directa en MBBMD train + test, con bootstrap por artículo. «Oraciones intervenidas» incluye las intervenciones conforme al protocolo D29 y no equivale necesariamente al estado EDITED de B5. Fuente: E10 `mbbmd.csv`.

En cobertura, A−B presenta una diferencia de 0,245 [0,107; 0,400] y C supera a B. No hay evidencia concluyente para distinguir A y C: A−C es 0,094 [−0,054; 0,263]. En intervención fuera de marcas, C supera tanto a A como a B en aproximadamente 3,4 puntos porcentuales, con IC pareados que excluyen cero. A y B no muestran una diferencia concluyente en esa medida. De esta forma, la evidencia favorece a A frente a B para localizar el objetivo principal con una intervención comparable fuera de marcas; no permite afirmar que todas las ediciones de A sean válidas ni que todas las ediciones de C fuera de marcas sean incorrectas.

### 5.4. XL-Sum: evaluación integrada (PI5)

La evaluación integrada permite estudiar el efecto de B1 y de los editores sobre las mismas 50 oraciones. A obtiene el mayor SARI puntual en SUBJ (56,8), mientras que C tiene el mayor edit-F1 puntual (0,144). La discrepancia entre métricas impide resumir el resultado como una victoria general de A en español. Todas las diferencias pareadas entre A, B y C en ese estrato tienen IC que incluyen cero, tanto para SARI como para edit-F1.

| Sistema | SARI SUBJ [IC 95 %] | edit-F1 SUBJ [IC 95 %] | EM total ponderado [IC 95 %] |
|---|---|---|---|
| Identidad | 25,3 [20,8; 28,7] | 0,000 [0,000; 0,000] | 0,607 [0,447; 0,754] |
| A | 56,8 [44,5; 65,7] | 0,092 [0,032; 0,188] | 0,607 [0,447; 0,754] |
| B | 43,6 [33,6; 55,5] | 0,056 [0,016; 0,117] | 0,594 [0,433; 0,747] |
| C | 44,8 [31,8; 58,7] | 0,144 [0,047; 0,280] | 0,594 [0,433; 0,740] |

**Tabla 9.** Resultados integrados de XL-Sum, estrato SUBJ (n=25) y EM total con ponderación poblacional (n=50). Fuente: T3/E10 `xlsum.csv`.

![Figura 5. Evaluación en español](figuras/F5_espanol.webp)

**Figura 5.** MBBMD: cobertura y edición fuera de marcas; XL-Sum: SARI por ruta de B1. Los IC de las dos primeras medidas se construyen por artículo y los de la última por grupo de noticia dentro de estrato. Fuente: F5/E10.

En la ruta OBJ todos los sistemas producen la misma copia y obtienen SARI de 32,5 [31,9; 33,0] y edit-F1 de cero. Esta igualdad es consecuencia de la arquitectura, no un resultado independiente de los editores. El EM ponderado de A es idéntico al de la identidad (0,607); B y C alcanzan 0,594. Así, la mejora de SARI en SUBJ no se traduce en una mejora observada de coincidencia exacta total. El resultado ilustra por qué se requiere una evaluación desagregada y una métrica que reconozca ediciones parcialmente correctas.

#### Efecto de la ruta de B1

La Tabla 10 cruza las rutas con el tipo de edición indicado por la referencia. Ocho de las 25 oraciones enviadas a OBJ requerían intervención (32 % [16; 52]); siete admitían borrado y una requería sustitución. La arquitectura no permite que ningún editor recupere esos casos. En SUBJ, 19 de 25 requerían intervención (76 % [60; 92]); seis no requerían cambios. Se obtienen ocho ediciones en A, 11 en B y 12 en C, sin afirmar que cada edición corresponda exactamente a una intervención necesaria.

| Ruta de B1 | Sin intervención | Borrado suficiente | Sustitución | Vacío | Total |
|---|---:|---:|---:|---:|---:|
| OBJ | 17 | 7 | 1 | 0 | 25 |
| SUBJ | 6 | 6 | 6 | 7 | 25 |
| Total sin ponderar | 23 | 13 | 7 | 7 | 50 |

**Tabla 10.** Enrutamiento frente al tipo de intervención de la referencia silver. Fuente: E09 `metricas_xlsum.json`, sección enrutamiento; recuentos reportados en la hoja de cifras.

La proporción poblacional estimada de oraciones que requieren intervención es 39,3 % [24,6; 55,3], frente al 54 % que se obtendría sin ponderar las dos rutas. La diferencia es esperable porque el muestreo sobrerrepresenta SUBJ respecto de su frecuencia poblacional. Como ilustración derivada de los tamaños de estrato y las tasas observadas, 0,834×0,32≈0,267 de todas las candidatas pertenecerían a la ruta OBJ y requerirían intervención; no se reporta un IC para ese cálculo adicional ni se presenta como una métrica congelada. Su utilidad es mostrar que el coste potencial de un falso negativo de enrutamiento puede ser alto incluso cuando una proporción menor de la ruta OBJ presenta errores. Esta observación no demuestra que mejorar B1 sea suficiente, pues también existe subintervención y error de localización dentro de SUBJ.

#### Agregación de SARI y edit-F1

SARI no es una media lineal de aciertos individuales. Se calcularon dos agregaciones del sistema integrado para evitar interpretar un resultado combinado como promedio de los estratos. La primera pondera las estadísticas suficientes antes de calcular la métrica; la segunda pondera las métricas calculadas separadamente. Ambas responden a preguntas diferentes.

| Sistema | SARI combinado [IC 95 %] | Media ponderada de SARI [IC 95 %] | edit-F1 combinado [IC 95 %] |
|---|---|---|---|
| Identidad | 31,7 [31,0; 32,3] | 31,3 [30,4; 32,0] | 0,000 [0,000; 0,000] |
| A | 61,7 [51,1; 67,5] | 36,5 [34,4; 38,1] | 0,055 [0,020; 0,112] |
| B | 50,2 [41,0; 61,3] | 34,4 [32,6; 36,4] | 0,034 [0,009; 0,070] |
| C | 50,2 [39,1; 62,5] | 34,6 [32,4; 36,9] | 0,090 [0,028; 0,179] |

**Tabla 11.** Agregaciones alternativas en XL-Sum con pesos poblacionales. Fuente: E10 `xlsum.csv`, decisión D30.

El SARI combinado de A (61,7) supera los valores de ambos estratos (32,5 y 56,8). Esto sería imposible para una media ponderada convencional, pero no para una métrica calculada a partir de estadísticas de operaciones combinadas. Las copias de OBJ aportan principalmente conservación y ningún borrado predicho; SUBJ aporta las operaciones de eliminación que determinan buena parte de la precisión de DELETE. El estimador combinado reúne así componentes de ambas rutas con denominadores diferentes. Por el contrario, el edit-F1 combinado incorpora las intervenciones necesarias pero omitidas de OBJ y resulta inferior al de SUBJ. La lectura principal del desempeño de cada editor debe hacerse por estrato; la métrica combinada caracteriza el corpus agregado bajo una definición explícita. No se cambia la implementación para forzar una media más intuitiva.

### 5.5. Síntesis de comparaciones pareadas

Las diferencias de las métricas principales se presentan en las secciones anteriores. La tabla completa de las comparaciones pareadas se conserva en el Anexo A; sus intervalos no están corregidos por multiplicidad.

### 5.6. Auditoría de salidas

B5 rechaza o declara incierta una fracción de las salidas editadas. Se reportan los recuentos sobre el universo de entradas y las tasas condicionales a EDITED para separar el riesgo entre las ediciones efectivamente realizadas de la propensión de cada sistema a editar.

| Corpus | Sistema | Editadas / entradas | PASS | UNCERTAIN | REJECT | No aceptadas / editadas |
|---|---|---:|---:|---:|---:|---:|
| WNC | A | 810/1.000 | 795 | 11 | 4 | 1,9 % |
| WNC | B | 244/1.000 | 230 | 2 | 12 | 5,7 % |
| WNC | C | 726/1.000 | 717 | 6 | 3 | 1,2 % |
| MBBMD | A | 753/1.760 | 739 | 1 | 13 | 1,9 % |
| MBBMD | B | 212/1.760 | 200 | 0 | 12 | 5,7 % |
| MBBMD | C | 882/1.760 | 876 | 2 | 4 | 0,7 % |
| XL-Sum SUBJ | A | 8/25 | 8 | 0 | 0 | 0,0 % |
| XL-Sum SUBJ | B | 11/25 | 10 | 0 | 1 | 9,1 % |
| XL-Sum SUBJ | C | 12/25 | 11 | 0 | 1 | 8,3 % |

**Tabla 13.** Auditoría de ediciones. PASS y porcentajes condicionales se calculan aritméticamente a partir de los recuentos suministrados E09/F6 (PASS=EDITED−UNCERTAIN−REJECT). No son estimaciones nuevas de la calidad del texto. En XL-Sum los denominadores son pequeños.

![Figura 6. Auditoría de las salidas editadas](figuras/F6_b5.webp)

**Figura 6.** Estados de B5 entre las ediciones, con recuentos sobre entradas totales. Fuente: F6/E10. El total de la barra corresponde al número de salidas editadas, no al total de oraciones procesadas.

En WNC y MBBMD, la proporción de ediciones no aceptadas es inferior al 6 % para los tres sistemas. En XL-Sum se registran tasas mayores para B y C, derivadas de un único rechazo por sistema. B presenta la mayor tasa de no aceptación en WNC y MBBMD, a pesar de ser el que menos edita. Por tanto, el conservadurismo entendido como baja frecuencia de intervención no garantiza una intervención correcta cuando esta ocurre.

La pista auditada de WNC mantiene SARI próximos a la pista primaria: A 67,1 [65,4; 68,8], B 43,1 [41,4; 45,0] y C 47,4 [45,9; 49,0]. La cobertura `y_audited` es de 98,4 % [97,6; 99,1] para A, 98,6 % [97,8; 99,3] para B y 99,1 % [98,5; 99,6] para C. El pequeño cambio no demuestra que B5 haya certificado la conservación del significado; indica que la política de abstención afecta relativamente pocas salidas en ese corpus. El control detecta cambios exclusivos de negación: cinco de los 12 rechazos de B en WNC; en MBBMD, 12 de los 13 rechazos de A, cinco de los 12 de B y los cuatro de C corresponden a esa regla. Los datos no permiten estimar la exhaustividad de detección de inversiones semánticas.

### 5.7. Coste de ejecución y trazabilidad

El cómputo pesado documentado corresponde a 263,4 minutos (4,39 h) de una RTX PRO 4000 Blackwell. Con una tarifa de 0,57 USD/h, el coste estimado es 2,50 USD. El Anexo B presenta la desagregación por etapa. La cifra mide los procesos de GPU registrados; no incluye preentrenamiento de modelos, preparación humana, sesiones inactivas, almacenamiento ni todo el desarrollo experimental.



La selección de ejemplos de B y C en desarrollo consumió 82,0 minutos, frente a 10,8 minutos del entrenamiento de A y 7,3 del entrenamiento de B1. Las evaluaciones conjuntas A/B/C sobre WNC y MBBMD consumieron 41,4 y 90,1 minutos. Los datos muestran que la inferencia generativa y la exploración de ejemplos son partidas relevantes del presupuesto registrado. No se deriva una razón exacta de velocidad A/B/C de estas duraciones agregadas, porque no aíslan el tiempo de cada sistema. Las latencias individuales mencionadas en el borrador de ejecución quedan pendientes de contrastar con la celda de medición; no son necesarias para sustentar la conclusión de rendimiento en WNC.

## 6. Discusión

### 6.1. Restricción estructural frente a competencia semántica

El resultado de WNC permite separar dos propiedades que podrían confundirse al diseñar un sistema de edición conservadora: la capacidad de garantizar un conjunto de salidas válidas y la capacidad de seleccionar la salida adecuada. B cumple la primera propiedad por construcción; A también la cumple mediante la representación K/D y la reconstrucción. Sin embargo, los resultados de localización y coincidencia son distintos. No basta con eliminar la posibilidad de alucinación por inserción literal: el modelo puede omitir la palabra que debía eliminar, suprimir una unidad factual, producir una oración vacía o conservar la valoración original.

La ventaja de A es particularmente marcada en las referencias compatibles con borrado, donde el problema de representabilidad se reduce. El entrenamiento supervisado proporciona correspondencia explícita entre unidades y acciones, mientras que B debe inferir esa correspondencia a partir de una plantilla y ejemplos. La diferencia es consistente con la hipótesis de que la especialización supervisada es ventajosa en esta tarea estructurada y con suficientes ejemplos, pero no demuestra que un encoder pequeño sea intrínsecamente superior a los LLM. Se necesitarían controles adicionales —por ejemplo, ajustar Qwen para predecir la misma máscara, o restringir A y B bajo volúmenes de supervisión comparables— para atribuir la ventaja al tamaño o arquitectura del modelo.

C produce más ediciones y mayor coincidencia con WNC que B, pero también introduce palabras y altera más unidades fuera de las marcas en MBBMD. Esta tensión resulta relevante para el objetivo inicial de reducir intervenciones no necesarias. No debe interpretarse como un intercambio universal entre fidelidad y libertad generativa: un borrado erróneo puede ser semánticamente más perjudicial que una sustitución válida. El resultado apoya estudiar ambas dimensiones de forma separada, mediante métricas de localización y controles de preservación, en lugar de seleccionar un modelo únicamente por el número de cambios o por un score agregado.

### 6.2. Diagnóstico de la localización: desplazamiento posicional de B (D26)

Uno de los hallazgos más informativos aparece al examinar dónde caen las acciones D. En desarrollo se observó que B tendía a borrar una unidad posterior a la referencia: 38 de 114 borrados correspondían a la posición siguiente, mientras 15 eran exactos. El fenómeno se registró antes de evaluar test, y se mantuvo la configuración para medirlo sin modificar el modelo a partir del resultado de prueba.

En las salidas editadas del subconjunto compatible de WNC test, A coloca el 92,3 % [89,9; 94,7] de sus borrados sobre la unidad exacta de la referencia. En B, solo el 19,9 % [13,7; 27,8] coincide y el 22,0 % [15,2; 30,6] cae sobre la siguiente. El 57,0 % [44,9; 67,1] corresponde a otras posiciones. El patrón no es únicamente un desplazamiento fijo: una mayoría de las acciones de B está en posiciones distintas de la exacta y de sus vecinas inmediatas (recuentos exactos en el Anexo C).

![Figura 7. Distribución de posiciones de borrado](figuras/F7_d26.webp)

**Figura 7.** Posición de las acciones D respecto de la unidad eliminada por la referencia. Denominadores: A, 483 borrados; B, 186 borrados, en el universo específico del diagnóstico D26. IC al 95 %. Fuente: F7/E10 `d26.csv`.



En el ejemplo registrado en el notebook, la referencia elimina «well» de la expresión «well known», mientras B elimina «known». La edición satisface la plantilla formal, pero no corresponde a la decisión de la referencia. Es un contraejemplo concreto a la idea de que una salida estructurada correcta garantiza una decisión de edición correcta.

Una posible explicación es la pérdida de correspondencia entre las unidades numeradas de entrada y una máscara generada sin índices explícitos; otras son una dificultad de aprendizaje en contexto, efectos de tokenización o una decisión semántica distinta del modelo. No se diagnosticó causalmente cuál de ellas explica el patrón. Una corrección global de −1 tampoco estaría justificada: desplazaría los borrados actualmente correctos y no resolvería el 57 % situado en otras posiciones. Un experimento posterior podría comparar representaciones con y sin índices, predecir un identificador explícito por acción, controlar la longitud y analizar el comportamiento antes y después de cada posición; la evaluación debería hacerse en un nuevo desarrollo o test, no mediante ajuste retrospectivo al test utilizado.

### 6.3. Métricas de edición y cambios no semánticos

El componente ADD de SARI proporciona otra observación relevante. A y B nunca añaden unidades léxicas en una salida válida; aun así, ADD no tiene por qué ser cero. En WNC, A obtiene 29,92 en ADD y B 2,89; en XL-Sum SUBJ, A obtiene 6,18. El borrado de una unidad une sus vecinas y crea n-gramas no contiguos en el original. Si la referencia produce la misma unión, esos n-gramas cuentan como adiciones acertadas según SARI, sin que exista una inserción real de palabras. Por ello no debe utilizarse el componente ADD como prueba de violación de la restricción. La propiedad se comprueba mediante la máscara y el reconstructor, no mediante SARI.

En C existe un fenómeno diferente: puede alterar elementos gráficos o introducir unidades. En MBBMD, 143 de sus oraciones editadas presentan solo cambios de mayúsculas, con 423 unidades asociadas a ese diagnóstico, y se registran 1.286 unidades insertadas. En WNC se observan cuatro oraciones con cambios solo de mayúsculas (34 unidades) y 351 unidades insertadas. Esas modificaciones no deben equipararse automáticamente a eliminación de lenguaje valorativo ni a errores factuales. Una inserción puede restaurar la gramática después de sustituir un predicado; una corrección de mayúsculas puede ser irrelevante para el objetivo. Su registro separado permite identificar actividad editorial que no necesariamente aporta a la neutralización.

### 6.4. Transferencia y propagación del error

La transferencia al español reúne tres cambios: lengua de evaluación, género textual (Wikipedia a prensa para el rescate) y definición de la referencia (edición paralela, marcas de sesgo o referencia silver). Ninguno se aisló mediante una comparación controlada. El desempeño reducido ante MBBMD no permite identificar por separado el impacto lingüístico, temático y de anotación. El incremento de F1 al usar el objetivo complementario y la baja prevalencia del objetivo principal advierten contra interpretar MBBMD como si fuera CheckThat! en español.

El protocolo integrado aporta evidencia adicional porque las referencias de XL-Sum responden a la intervención deseada por el investigador y no exclusivamente a las marcas de un corpus externo. El hallazgo central es la asimetría del enrutamiento: las decisiones OBJ son irreversibles dentro del flujo, mientras SUBJ abre la posibilidad de corregir, conservar o abstenerse. Si B1 omite una oración que debería editarse, aumentar la capacidad de A/B/C no cambia la salida. Si B1 envía una oración no valorativa a SUBJ, el editor puede preservarla, pero también introducir una intervención innecesaria. La necesidad de intervención estimada por ruta no equivale al recall de subjetividad del benchmark nativo: se refiere al criterio de la referencia silver.

Dentro de SUBJ también existe subintervención. La referencia requiere cambios en 19 oraciones y cada sistema produce entre ocho y 12 salidas EDITED. Además, siete referencias de ese estrato son vacías, lo que obliga a distinguir la decisión de descartar contenido de la edición de una oración. La diferencia entre necesidad de intervención y edición observada no se traduce directamente en un recall de rescate sin un cruce por ID y estado. Por tanto, el resultado no identifica a B1 como el único cuello de botella, pero sí como una limitación que no puede resolverse mejorando solo los editores.

### 6.5. Preservación de contenido y auditoría

B5 hace observable una parte de los errores semánticos. La regla de negación es útil porque ataca una transformación de alto impacto que es perfectamente compatible con el borrado estricto. Los rechazos registrados muestran la pertinencia de conservar esta comprobación. Sin embargo, el léxico cerrado no capta todos los cambios de alcance, negaciones implícitas o modificaciones conjuntas de negación y predicado. La regla es deliberadamente limitada y no puede tomarse como un verificador general de polaridad proposicional.

NLI de X hacia Y evalúa una relación direccional. Si X afirma que dos personas participaron en un evento y Y afirma que una de ellas participó, la segunda oración puede estar implicada por la primera, aunque la edición haya perdido información. A la inversa, una edición deseable de un calificativo o un verbo cargado puede no ser reconocida como implicada por el modelo NLI. El sistema puede aceptar una pérdida de contenido o rechazar una edición legítima. El ejemplo de A que deja «por supuesto» reducido a «por» y supera la auditoría ilustra además que la fluidez y la integridad sintáctica no están garantizadas por NLI ni por la subsecuencia. La presencia de algunos casos de esta clase en el registro impide interpretar PASS como validación de significado completo.

La doble pista `y_raw`/`y_audited` es, por tanto, más importante que la tasa de aceptación en sí. Permite medir lo que el editor produjo y lo que el sistema decide entregar, sin ocultar fallos mediante copia ni confundir abstención con neutralización exitosa. La baja frecuencia de rechazos puede indicar que los sistemas generan pocas contradicciones detectables, que el auditor tiene poca sensibilidad a ciertos errores o una combinación de ambos. Sin etiquetas humanas independientes sobre las salidas no puede cuantificarse esa sensibilidad.

La preservación de contenido debe definirse en términos de qué afirmaciones permanecen, no solo de cuántas palabras se conservan. Una evaluación futura debería considerar entidades, cantidades, temporalidad, atribución, negación y modalidad por separado. Se podría comparar el conjunto de proposiciones factuales reportadas en X con las retenidas en Y, y utilizar NLI de forma auxiliar, sin exigir equivalencia total entre original y edición, ya que la eliminación de valoración es precisamente el objetivo del trabajo. Tal evaluación requeriría un protocolo de anotación que separe contenido factual, postura de fuentes y valoración del autor.

### 6.6. Limitaciones y validez de las conclusiones

**Validez del constructo.** Los cuatro corpus operacionalizan fenómenos distintos (§1.2); ni la detección de subjetividad ni la coincidencia con marcas o referencias permiten establecer veracidad o neutralidad general.

**Validez interna.** Las comparaciones entre estrategias completas no identifican efectos causales aislados de arquitectura, supervisión o restricciones (§6.1). La evaluación externa de CheckThat! tampoco iguala los datos y presupuestos de los equipos.

**Validez estadística.** La muestra integrada de 25 oraciones por ruta produce IC amplios. La exclusión de cero de los intervalos de WNC y MBBMD es evidencia para comparaciones particulares, no una corrección conjunta por multiplicidad. No se midió variación por semillas. En CheckThat! se remuestrean oraciones por falta de identificadores de artículo, lo cual puede subestimar la incertidumbre si existe dependencia intradocumento. La comparación griega mantiene fijas las dos instancias Uncertain, de modo que su IC es condicional a la composición del benchmark.

**Validez externa.** Los datos de WNC están en inglés y provienen de Wikipedia; B1 se ajusta en cinco idiomas sin español; B/C reciben ejemplos de edición en inglés. Los datos en español proceden de prensa española y BBC Mundo, no de una muestra representativa de medios colombianos. No se compararon *translate-train* y *translate-test* con transferencia directa; por ello no se conoce si traducir entrenamiento o evaluación produciría una mejora ni cuánto se debe a artefactos de traducción. La transferencia aquí estudiada es sin ajuste de tarea en español, no ausencia de exposición al español durante el preentrenamiento.

**Referencias y evaluación semántica.** El uso de referencias silver validadas hace explícito el criterio de intervención, pero no reemplaza un conjunto gold con anotadores independientes. El control de anclaje de diez oraciones mitiga una preocupación concreta sin eliminar sesgos de selección, estilo o criterio del investigador. No se hizo una evaluación humana ciega de A/B/C; por consiguiente, el proyecto no demuestra una tasa de preservación del significado. El análisis de errores documentado aporta ejemplos y recuentos, no una medida exhaustiva de calidad factual.

**Granularidad y alcance.** El procesamiento aislado de oraciones impide resolver correferencia, omisiones y encuadre de artículo. B4 (modalidad), la regla de atribución y la cascada híbrida se retiraron del alcance implementado.

### 6.7. Consideraciones éticas y uso responsable

Un sistema que transforma noticias puede convertirse en una fuente de distorsión si su salida se presenta como más verdadera o imparcial por el hecho de haber sido editada. Eliminar calificativos, atribuciones o modalidades puede cambiar el sentido de declaraciones legítimas y producir un texto aparentemente objetivo que conserva una falsedad. Una baja tasa de rechazo de B5 no resuelve este problema. El sistema debe presentarse como asistencia al análisis textual, no como árbitro de verdad ni filtro editorial autónomo.

La subjetividad tampoco es intrínsecamente indeseable. La opinión, el testimonio, las evaluaciones de riesgo y las expresiones de incertidumbre pueden ser información necesaria, particularmente cuando se atribuyen a una fuente identificable. Suprimirlas sistemáticamente puede empobrecer el registro periodístico. El diseño de una aplicación requiere distinguir la voz del autor de la voz de la fuente y conservar los elementos de contexto necesarios para interpretar una edición.

En una eventual integración con procesos de verificación se propone conservar el texto original, el texto editado, los offsets o acciones cuando existan, la razón de intervención, el estado de auditoría y la versión de los modelos. Las salidas inciertas o rechazadas deben poder examinarse, no desaparecer sin trazabilidad. El usuario final debería tener acceso a la noticia original y conocer que la edición no constituye verificación externa. Estas son recomendaciones de uso derivadas de los riesgos observados, no funcionalidades de interfaz evaluadas en el proyecto.

Los resultados tampoco permiten afirmar que el sistema actúe igual ante variedades regionales, grupos sociales, posiciones políticas o temas diferentes. Evaluar tales disparidades exige datos representativos y protocolos que no reduzcan la definición de valoración a una preferencia ideológica. La distribución de fuentes y las licencias de los textos deben considerarse antes de una redistribución o un uso fuera del contexto académico.

## 7. Conclusiones y trabajo futuro

Este estudio implementó y evaluó un flujo de detección de subjetividad y rescate de contenido factual reportado mediante tres estrategias de edición, manteniendo separadas la clasificación, la intervención y la auditoría. En CheckThat! 2025, B1 obtuvo un rendimiento competitivo frente a referencias internas y externas: 0,699 de macro-F1 multilingüe, con una diferencia pareada de 0,190 frente a TF-IDF. Su desempeño frente a las marcas de MBBMD y el análisis de rutas de XL-Sum muestran, sin embargo, que ese resultado no se traslada automáticamente al problema operativo en español.

En WNC, el etiquetador A superó a las dos configuraciones de Qwen en SARI y edit-F1, especialmente cuando la referencia admite borrado. La decodificación restringida de B logró la garantía formal de no introducir palabras en una salida válida, pero su capacidad de localizar el borrado fue reducida. La edición libre C mejoró las métricas respecto de B en WNC y la cobertura de marcas en MBBMD, acompañada de una mayor intervención fuera de marcas. En consecuencia, el resultado más sólido favorece la estrategia supervisada especializada en el dominio de evaluación de WNC, no una afirmación general sobre la superioridad de modelos pequeños ni una demostración de que el borrado estricto garantice preservación factual.

En español, A mostró mayor cobertura que B en MBBMD, con intervención fuera de marcas comparable. A y C no presentaron diferencias concluyentes en cobertura, y ninguna comparación pareada entre editores en XL-Sum SUBJ permitió establecer superioridad con la muestra disponible. La discrepancia entre SARI y edit-F1, el efecto irreversible del enrutamiento OBJ y las limitaciones de B5 son elementos centrales para decidir qué mejorar antes de ampliar la arquitectura. La evidencia permite caracterizar dónde se pierde información y qué propiedades se garantizan, pero no demuestra que el sistema produzca una representación factual completa o libre de sesgo.

El trabajo futuro se prioriza según los problemas observados: primero, construir un conjunto de evaluación español con 100–200 oraciones de noticias colombianas, anotación independiente y referencias de edición que separen suficiencia del borrado, sustitución, atribución y preservación semántica; segundo, comparar transferencia directa, translate-train y translate-test bajo el mismo conjunto de evaluación y con IC por artículo, además de estudiar el efecto del umbral de B1 y de una ruta de incertidumbre; tercero, diagnosticar la correspondencia posicional de B mediante controles de formato y supervisión; cuarto, ampliar la auditoría para identificar pérdidas de hechos y evaluar el significado mediante anotación humana ciega. Una vez disponibles esos controles, sería pertinente estudiar una cascada que utilice borrado por defecto y permita sustitución cuando la operación restringida resulte insuficiente. La incorporación de modalidad, atribución y contexto de párrafo permitiría acercarse a la motivación original, pero requiere criterios y datos propios para no confundir subjetividad con factualidad. Finalmente, se deberían repetir entrenamientos con varias semillas, incorporar comparadores como XLM-R y estudiar alternativas de edición con supervisión equivalente.

## 8. Disponibilidad y reproducibilidad

La ejecución se organizó en un notebook modular con etapas E01–E10, artefactos congelados y claves de reutilización basadas en configuración, código y datos. Según el registro de ejecución, los pesos de B1 y A se recuperaron desde sus respaldos de Hugging Face (revisiones `6836d6de` y `28f6f1b9`), se recalcularon las métricas E10 sobre las predicciones congeladas y se verificó la identidad de las figuras y tablas entre dos regeneraciones. Los manifiestos y SHA-256 permiten rastrear las dependencias. Esto respalda la repetibilidad del análisis sobre artefactos conservados, no la reproducibilidad de un nuevo entrenamiento desde cero.

Un aspecto de ingeniería fue la modificación posterior de documentación sin invalidar los artefactos. El registro D34 indica que la huella original de código en Python 3.12 incluía las docstrings. Para conservar la trazabilidad de artefactos ya generados, se congeló la huella anterior indexada por una representación canónica del código que excluye docstrings y se creó `infra/verificar_d34.py` para verificar la correspondencia. Esta comprobación está acotada a las modificaciones documentales registradas; no constituye una prueba general de equivalencia semántica de programas.

La reproducibilidad también está condicionada por la precisión numérica, el hardware y la segmentación. La inferencia final de B1 se realizó en fp32 después de identificar dependencia del lote en bf16. El registro menciona diferencias de una o dos oraciones por partición al ejecutar SaT en otra GPU. En consecuencia, las cifras oficiales se vinculan a las salidas congeladas. No se realizó la repetición completa de entrenamiento propuesta inicialmente. Las direcciones exactas de los repositorios de pesos y los manifiestos de publicación deben incorporarse al material complementario una vez comprobados. No se declara su disponibilidad pública efectiva sin verificar los enlaces.

## Referencias

[1] Wardle, C., y Derakhshan, H. (2017). *Information Disorder: Toward an Interdisciplinary Framework for Research and Policy Making*. Council of Europe. https://rm.coe.int/information-disorder-toward-an-interdisciplinary-framework-for-researc/168076277c

[2] Wiebe, J., Wilson, T., Bruce, R., Bell, M., y Martin, M. (2004). Learning subjective language. *Computational Linguistics*, 30(3), 277–308. https://doi.org/10.1162/0891201041850885

[3] Ruggeri, F., et al. (2025). Overview of the CLEF-2025 CheckThat! Lab Task 1 on Subjectivity in News Articles. *CLEF 2025 Working Notes*, CEUR Workshop Proceedings 4038, 681–694. https://ceur-ws.org/Vol-4038/paper_51.pdf

[4] Antici, F., Ruggeri, F., Galassi, A., Korre, K., Muti, A., Bardi, A., Fedotova, A., y Barrón-Cedeño, A. (2024). A Corpus for Sentence-Level Subjectivity Detection on English News Articles. *LREC-COLING 2024*, 273–285. https://aclanthology.org/2024.lrec-main.25/

[5] Elbouanani, A., Dufraisse, E., Tuo, A., y Popescu, A. (2025). CEA-LIST at CheckThat! 2025: Evaluating LLMs as Detectors of Bias and Opinion in Text. *CLEF 2025 Working Notes*, 896–911. https://arxiv.org/abs/2507.07539

[6] Gurumurthy, K., et al. (2025). TIFIN at CheckThat! 2025: Cross-Lingual Subjectivity Classification in News through Monolingual, Multilingual, and Zero-Shot Learning. *CLEF 2025 Working Notes*, 935–952. https://ceur-ws.org/Vol-4038/ (entrada TIFIN, Task 1).

[7] Al-Smadi, M. (2025). QU-NLP at CheckThat! 2025: Multilingual Subjectivity in News Articles Detection Using Feature-Augmented Transformer Models with Sequential Cross-Lingual Fine-Tuning. *CLEF 2025 Working Notes*, 763–774. https://ceur-ws.org/Vol-4038/ (entrada QU-NLP).

[8] Rahman, M. A., Al Amin, M., Dewan, M. S., Hasan, M. J., y Rahman, M. A. (2025). SmolLab_SEU at CheckThat! 2025: How Well Do Multilingual Transformers Transfer Across News Domains for Cross-lingual Subjectivity Detection? *CLEF 2025 Working Notes*, 1107–1120. https://ceur-ws.org/Vol-4038/ (entrada SmolLab_SEU).

[9] Sahitaj, A., et al. (2025). XplaiNLP at CheckThat! 2025: Multilingual Subjectivity Detection with Finetuned Transformers and Prompt-Based Inference with Large Language Models. *CLEF 2025 Working Notes*, 1156–1166. https://arxiv.org/abs/2509.12130

[10] Ahmad, M., y Chy, A. N. (2025). CSECU-Learners at CheckThat! 2025: Multilingual Transformer-based Approach for Subjectivity Detection in News Articles Across Multilingual and Zero-shot Settings. *CLEF 2025 Working Notes*, 754–762. https://ceur-ws.org/Vol-4038/ (entrada CSECU-Learners).

[11] Fasulo, M., Babboni, L., y Tedeschini, L. (2025). AI Wizards at CheckThat! 2025: Enhancing Transformer-Based Embeddings with Sentiment for Subjectivity Detection in News Articles. *CLEF 2025 Working Notes*, 912–925. https://ceur-ws.org/Vol-4038/ (entrada AI Wizards).

[12] Pryzant, R., Diehl Martinez, R., Dass, N., Kurohashi, S., Jurafsky, D., y Yang, D. (2020). Automatically Neutralizing Subjective Bias in Text. *Proceedings of AAAI*, 34(1). https://doi.org/10.1609/aaai.v34i01.5385

[13] Spinde, T., Plank, M., Krieger, J.-D., Ruas, T., Gipp, B., y Aizawa, A. (2021). Neural Media Bias Detection Using Distant Supervision With BABE — Bias Annotations By Experts. *Findings of EMNLP 2021*. https://aclanthology.org/2021.findings-emnlp.101/

[14] Rodrigo-Ginés, F.-J., Carrillo-de-Albornoz, J., y Plaza, L. (2024). A systematic review on media bias detection: What is media bias, how it is expressed, and how to detect it. *Expert Systems with Applications*, 237, 121641. https://doi.org/10.1016/j.eswa.2023.121641

[15] Rodrigo-Ginés, F.-J., Carrillo-de-Albornoz, J., y Plaza, L. (2026). MBBMD: Media Bias Bias-Mitigated Dataset (v2.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.19160881

[16] Rodrigo-Ginés, F.-J., Carrillo-de-Albornoz, J., y Plaza, L. (2026). Media Bias Bias-Mitigated Dataset (MBBMD): A Hierarchical, Perspectivist, and Counterfactually-Augmented Corpus for Bias Detection in Spanish News. *Procesamiento del Lenguaje Natural*, 76, 53–64. https://doi.org/10.26342/2026-76-4

[17] Malmi, E., Krause, S., Rothe, S., Mirylenka, D., y Severyn, A. (2019). Encode, Tag, Realize: High-Precision Text Editing. *EMNLP-IJCNLP 2019*. https://aclanthology.org/D19-1510/

[18] Mallinson, J., Severyn, A., Malmi, E., y Garrido, G. (2020). FELIX: Flexible Text Editing Through Tagging and Insertion. *Findings of EMNLP 2020*. https://aclanthology.org/2020.findings-emnlp.111/

[19] Geng, S., Josifoski, M., Peyrard, M., y West, R. (2023). Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning. *EMNLP 2023*. https://aclanthology.org/2023.emnlp-main.674/

[20] Xu, W., Napoles, C., Pavlick, E., Chen, Q., y Callison-Burch, C. (2016). Optimizing Statistical Machine Translation for Text Simplification. *Transactions of the Association for Computational Linguistics*, 4. https://aclanthology.org/Q16-1029/

[21] Alva-Manchego, F., Martin, L., Scarton, C., y Specia, L. (2019). EASSE: Easier Automatic Sentence Simplification Evaluation. *EMNLP-IJCNLP 2019: System Demonstrations*. https://aclanthology.org/D19-3009/

[22] Zhang, T., Kishore, V., Wu, F., Weinberger, K. Q., y Artzi, Y. (2020). BERTScore: Evaluating Text Generation with BERT. *ICLR 2020*. https://arxiv.org/abs/1904.09675

[23] Salazar, J., Liang, D., Nguyen, T. Q., y Kirchhoff, K. (2020). Masked Language Model Scoring. *ACL 2020*. https://aclanthology.org/2020.acl-main.240/

[24] Hasan, T., et al. (2021). XL-Sum: Large-Scale Multilingual Abstractive Summarization for 44 Languages. *Findings of ACL-IJCNLP 2021*, 4693–4703. https://aclanthology.org/2021.findings-acl.413/

[25] Frohmann, M., Sterner, I., Vulić, I., Minixhofer, B., y Schedl, M. (2024). Segment Any Text: A Universal Approach for Robust, Efficient and Adaptable Sentence Segmentation. *EMNLP 2024*. https://aclanthology.org/2024.emnlp-main.665/

[26] He, P., Gao, J., y Chen, W. (2023). DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing. *ICLR 2023*. https://arxiv.org/abs/2111.09543

[27] Qwen Team. (2024). Qwen2.5 Technical Report. *arXiv:2412.15115*. https://arxiv.org/abs/2412.15115

[28] Laurer, M. `mDeBERTa-v3-base-mnli-xnli` [Modelo]. Hugging Face, revisión `8adb042`. https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli

[29] Koehn, P. (2004). Statistical Significance Tests for Machine Translation Evaluation. *EMNLP 2004*. https://aclanthology.org/W04-3250/

---

## Anexo A. Comparaciones pareadas completas

La Tabla 12 concentra las comparaciones A/B/C. Se mantienen los signos originales de las diferencias para evitar invertir la interpretación de las medidas de intervención fuera de marcas. Los IC que incluyen cero se describen como no concluyentes, no como evidencia de equivalencia.

| conjunto        | par   | métrica             | diferencia [IC 95 %]    |    n | IC sin el 0   |
|:----------------|:------|:--------------------|:------------------------|-----:|:--------------|
| WNC test        | A−B   | SARI                | 24,6 [22,3; 26,8]       |  999 | sí            |
| WNC test        | A−B   | edit-F1             | 0,551 [0,517; 0,584]    |  999 | sí            |
| WNC test        | A−C   | SARI                | 19,6 [17,7; 21,5]       |  999 | sí            |
| WNC test        | A−C   | edit-F1             | 0,322 [0,288; 0,355]    |  999 | sí            |
| WNC test        | B−C   | SARI                | -4,9 [-7,1; -2,8]       | 1000 | sí            |
| WNC test        | B−C   | edit-F1             | -0,228 [-0,261; -0,194] | 1000 | sí            |
| WNC compatibles | A−B   | SARI                | 44,1 [38,5; 49,7]       |  503 | sí            |
| WNC compatibles | A−B   | edit-F1             | 0,783 [0,742; 0,823]    |  503 | sí            |
| WNC compatibles | A−C   | SARI                | 37,6 [33,4; 41,2]       |  503 | sí            |
| WNC compatibles | A−C   | edit-F1             | 0,465 [0,420; 0,510]    |  503 | sí            |
| WNC compatibles | B−C   | SARI                | -6,5 [-11,8; -1,3]      |  503 | sí            |
| WNC compatibles | B−C   | edit-F1             | -0,318 [-0,371; -0,264] |  503 | sí            |
| MBBMD           | A−B   | cobertura de marcas | 0,245 [0,107; 0,400]    | 1759 | sí            |
| MBBMD           | A−B   | % fuera de marcas   | -0,01 [-0,53; 0,45]     | 1759 | no            |
| MBBMD           | A−C   | cobertura de marcas | 0,094 [-0,054; 0,263]   | 1759 | no            |
| MBBMD           | A−C   | % fuera de marcas   | -3,38 [-4,30; -2,58]    | 1759 | sí            |
| MBBMD           | B−C   | cobertura de marcas | -0,151 [-0,303; -0,021] | 1760 | sí            |
| MBBMD           | B−C   | % fuera de marcas   | -3,37 [-4,26; -2,46]    | 1760 | sí            |
| XL-Sum SUBJ     | A−B   | SARI                | 13,1 [-2,1; 26,0]       |   25 | no            |
| XL-Sum SUBJ     | A−B   | edit-F1             | 0,036 [-0,031; 0,129]   |   25 | no            |
| XL-Sum SUBJ     | A−C   | SARI                | 11,9 [-2,1; 26,4]       |   25 | no            |
| XL-Sum SUBJ     | A−C   | edit-F1             | -0,052 [-0,131; 0,034]  |   25 | no            |
| XL-Sum SUBJ     | B−C   | SARI                | -1,2 [-18,3; 16,4]      |   25 | no            |
| XL-Sum SUBJ     | B−C   | edit-F1             | -0,088 [-0,224; 0,025]  |   25 | no            |

**Tabla A1.** Diferencias pareadas con IC bootstrap al 95 %. En SARI se usan puntos en la escala 0–100; en edit-F1 y cobertura se utilizan proporciones; «fuera de marcas» se expresa en puntos porcentuales. Fuente: T4/E10. Los intervalos no están ajustados por comparaciones múltiples.


## Anexo B. Coste de cómputo por etapa

| etapa   | proceso                                                 | minutos   | USD   |
|:--------|:--------------------------------------------------------|:----------|:------|
| E02     | Segmentación SaT de XL-Sum (2.5b)                       | 9,9       | 0,094 |
| E04     | PoC de B: carga de Qwen, pruebas y piloto (3.1c–3.1e)   | 6,0       | 0,057 |
| E05     | Entrenamiento de B1, 8 épocas (3.2d)                    | 7,3       | 0,070 |
| E06     | Entrenamiento de A, 5 épocas (3.3c)                     | 10,8      | 0,103 |
| E07     | Pasadas de dev de B y C, k ∈ {4, 8, 16} (3.4c–3.4d)     | 82,0      | 0,779 |
| E08     | B5 sobre dev y XL-Sum val (3.5d) y B1 en val (3.5c)     | 6,3       | 0,060 |
| E09     | B1 en CheckThat! test y MBBMD (4.2d)                    | 0,1       | 0,001 |
| E09     | A, B y C en WNC test (4.2e)                             | 41,4      | 0,393 |
| E09     | A, B y C en MBBMD (4.2f)                                | 90,1      | 0,856 |
| E09     | B5 en WNC test y MBBMD (4.2g)                           | 6,0       | 0,057 |
| E09     | B1 en las 127.125 candidatas de XL-Sum test (4.2a)      | 2,3       | 0,021 |
| E09     | XL-Sum integrado: B y C en 25 SUBJ y B5 (4.2h–4.2i)     | 1,1       | 0,011 |
| total   | cómputo pesado (GPU RTX PRO 4000 Blackwell, 0,57 USD/h) | 263,4     | 2,50  |

**Tabla B1.** Tiempo y coste de cómputo pesado registrado. Fuente: T5/E10 `costes.csv`. La suma de las etapas se reporta con los redondeos originales.


## Anexo C. Distribución exacta del diagnóstico D26

| Posición respecto a referencia | A (n=483) | B (n=186) |
|---|---|---|
| Exacta | 446 (92,3 %) [89,9; 94,7] | 37 (19,9 %) [13,7; 27,8] |
| Siguiente (+1) | 0 (0,0 %) [0,0; 0,0] | 41 (22,0 %) [15,2; 30,6] |
| Anterior (−1) | 5 (1,0 %) [0,2; 2,0] | 2 (1,1 %) [0,0; 2,4] |
| Otra | 32 (6,6 %) [4,5; 8,9] | 106 (57,0 %) [44,9; 67,1] |

**Tabla C1.** Localización del borrado D26. El porcentaje es sobre las acciones D analizadas, no sobre todas las oraciones ni todas las acciones posibles. Fuente: E10 `d26.csv`.

