# Notas de revisión — fuera del artículo

## 1. Alcance de esta versión

Esta es una redacción autónoma centrada en contenido. No es una edición de la plantilla ACM ni una verificación de la extensión final de 20 páginas. Se utilizó la Entrega 1 para recuperar la motivación, antecedentes y selección de datos, y el borrador final, la guía, las tablas T1–T5 y las figuras F1–F7 para describir lo realmente ejecutado. La sección de discusión incorpora interpretaciones derivadas de la evidencia y recomendaciones de trabajo futuro; todavía no incorpora las ideas adicionales del autor, que se aportarán en la siguiente iteración.

## 2. Correspondencia con el feedback docente

| Observación | Incorporación en el artículo | Estado |
|---|---|---|
| Al menos siete trabajos; ampliar la revisión técnica | Secciones 2.1–2.4; sistemas ganadores de CheckThat! 2025, LaserTagger, FELIX, decodificación restringida y métricas de edición. 29 entradas bibliográficas en total, incluidos artículos, recursos y un modelo. | Incorporado |
| Analítica propia, no solo de las publicaciones | Figura 1, recuentos por partición, desbalance, cambio de distribución y análisis de longitudes reportado por el notebook. | Incorporado; F1b–F1d no se adjuntaron. No se inventan n-gramas o nubes. |
| Evaluación de clasificación y rescate | Macro-F1, SARI, edit-F1, EM, métricas proxy, comparaciones pareadas y auditoría. Token-F1 se define, pero los valores no se adjuntaron en las tablas. | Incorporado con esa salvedad |
| Modelos, baselines y splits explícitos | Tablas 1–3 y protocolo de evaluación. Clase mayoritaria identificada como baseline; no se inventan sus scores. XLM-R se presenta como alternativa no ejecutada. | Incorporado |
| Resolver licencias | Tabla de procedencia y licencias registradas, revisiones y alcance de licencias. | Incorporado; verificar cobertura de licencia de textos WNC y todas las particiones CheckThat! antes de redistribuir. |
| Etiquetado de tokens vs LLM restringido | A/B/C con representación, configuración, comparación y diagnóstico D26. | Ejecutado e incorporado |
| Zero-shot, translate-train y translate-test; IC bootstrap | Evaluación sin ajuste de tarea en español y bootstrap por unidades apropiadas. | Parcial: no se ejecutaron las dos variantes de traducción. |
| Noticias colombianas y evaluación humana de preservación | Referencias silver validadas y control de anclaje de XL-Sum; propuesta de evaluación independiente en noticias colombianas. | Parcial: no se ejecutó la evaluación humana ciega ni la anotación de 100–200 noticias colombianas. |

## 3. Correcciones y decisiones editoriales aplicadas

- Se describe B1 → A/B/C → B5, no el plan anterior con B4. No se afirma que se filtren eventos irrealis ni atribuciones.
- Se distingue entre 9 archivos de test y 8 idiomas presentes en las pistas individuales de test; la pista multilingüe no es otro idioma. Los 11.151 registros de desarrollo corresponden al total bruto; 11.138 es el total tras excluir 13 solapamientos. Los 3.120 registros de test incluyen dos Uncertain; la figura de clases principales representa 3.118.
- Se conserva la evaluación oficial de griego con tres clases; el resultado binario alternativo no se utiliza para el ranking. La posición hipotética no se presenta como una participación real ni se compara estadísticamente con equipos sin sus predicciones.
- Se separa el F1 positivo de MBBMD del macro-F1 de CheckThat!. Se conservan los valores bajos de precisión proxy. Se distingue la cobertura de marcas de una neutralización correcta.
- Se evita afirmar que A es superior en español: A presenta el mayor SARI puntual en XL-Sum, C el mayor edit-F1 puntual, y las diferencias pareadas entre editores no son concluyentes.
- Se corrige la generalización de «menos de 6 %» en B5: aplica a WNC/MBBMD, no a XL-Sum, donde un rechazo representa 9,1 % de las ediciones de B y 8,3 % de C. Se explicitan los denominadores y se calculan los recuentos PASS por resta.
- El desfase +1 de B se presenta como patrón parcial, no como causa probada o como explicación de todos sus errores. El 57 % de los borrados cae en otras posiciones.
- Se diferencia la garantía de subsecuencia de la preservación semántica. PASS no certifica fidelidad completa, fluidez ni verdad.
- Se conserva el doble estimador SARI de XL-Sum: combinado sobre estadísticas suficientes y media ponderada de estratos. El valor superior a ambos estratos no se corrige artificialmente.
- Se conserva la cifra de coste registrado, 2,50 USD, sin convertirla en coste completo ni en una medición exacta de latencias por modelo.
- Se traslada la tabla completa de comparaciones pareadas, el detalle de costes y el recuento exacto de D26 a anexos para evitar repetir el cuerpo del artículo. La descripción de la reproducibilidad distingue regeneración de métricas de reentrenamiento.
- Las tasas nuevas calculadas aritméticamente se identifican como derivadas, no como nuevos experimentos. Se añade una ilustración del coste potencial de enrutamiento (83,4 % × 32 % ≈ 26,7 %), separada de las métricas congeladas y sin fabricar IC.

## 4. Control previo a la entrega en ACM

Los notebooks, el MASTER_PLAN completo y los JSON/CSV detallados E05–E10 no fueron adjuntados a esta conversación. Por tanto, se contrastaron cifras con las tablas, las figuras y la hoja de cifras del borrador, no con una ejecución independiente. Para cerrar la exigencia del profesor de coincidencia con los notebooks, faltan estas comprobaciones puntuales:

| Prioridad | Comprobación | Fuente interna esperada |
|---|---|---|
| Alta | Confirmar implementación exacta de SARI: el protocolo indica precisión de DELETE; la publicación EASSE describe una variante corpus-level que usa F1 para DELETE. No recalcular ni cambiar resultados sin identificar el commit y la opción usada. | E03/D12k, implementación y commit de EASSE |
| Alta | Completar los hiperparámetros de reproducibilidad que no constan en T2: optimizador, scheduler, longitud máxima, reglas exactas de tokenización/alineación y versiones de dependencias. | E05/E06, D11, notebook y requirements |
| Alta | Precisar las categorías del objetivo complementario de MBBMD y definición operativa de intervención, incluyendo inserciones y mayúsculas. | D12f/D29, `b1_mbbmd.csv`, `mbbmd.csv`, código de métricas |
| Alta | Cotejar las cifras y posiciones oficiales con los CSV detallados; contrastar el significado de los 6 AVISO del validador de referencias XL-Sum. | E09/E10, tabla oficial, CM02 |
| Media | Incorporar Token-F1 y scores del baseline mayoritario si están disponibles, y decidir si añaden valor respecto de las métricas ya incluidas. | E10 `wnc.csv`, `xlsum.csv`, `checkthat.csv` |
| Media | Recuperar F1b–F1d de la exploración y, si existe, una tabla T6 de ejemplos reales con identificadores y fuentes permitidas. Las cifras de longitudes se tomaron del borrador, no de imágenes adjuntas. | E02, celda 1.4b y E10, celda 5.7g |
| Media | Comprobar licencias efectivas de los textos y enlaces públicos a checkpoints, datasets y manifiestos antes de publicar. | D22/D32/D35 y repositorios |
| Media | Confirmar latencia individual A/B/C si se desea hacer una afirmación de eficiencia por oración. Se dejó fuera del resultado principal al estar marcada VERIFICAR. | Celda 5.5a |
| Editorial | Completar metadatos BibTeX y pasar a formato ACM; ajustar longitud al límite de 20 páginas sin referencias ni anexos. | Plantilla ACM y bibliografía final |

## 5. Organización del paquete

- `informe.md`: primera versión del artículo, con bibliografía y anexos.
- `figuras/`: las siete figuras proporcionadas, sin modificaciones.
- `NOTAS_REVISION.md`: este documento de control, que no forma parte del manuscrito.

Las referencias nuevas se identificaron en fuentes académicas públicas, principalmente ACL Anthology, CEUR-WS y arXiv. El artículo conserva citas numéricas con enlaces para facilitar la migración posterior a BibTeX. No se exige que las notas de revisión se incorporen al manuscrito.
