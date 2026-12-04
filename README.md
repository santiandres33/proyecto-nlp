# Proyecto NLP · Fase 1: subjetividad y rescate por edición a nivel de oración

Muchas oraciones de noticias mezclan hechos con valoraciones del autor. Este proyecto:
- detecta las oraciones subjetivas con **B1**, un mDeBERTa-v3 entrenado en CheckThat! 2025;
- compara tres estrategias para «rescatarlas», editando lo mínimo para quitar la carga valorativa sin tocar los hechos:
  - **A:** un etiquetador mDeBERTa-v3 que decide qué palabras borrar, entrenado con WNC;
  - **B:** Qwen2.5-7B-Instruct con decodificación restringida a borrar;
  - **C:** Qwen2.5-7B-Instruct con edición mínima libre;
- audita cada edición con **B5** (estructura, negación y NLI).

Todo el trabajo está en un solo notebook, [`proyecto_nlp.ipynb`](proyecto_nlp.ipynb). Las decisiones (Dxx), el protocolo y el registro de cada ejecución están en [`MASTER_PLAN.md`](MASTER_PLAN.md): §8.1 para decisiones y §9 para el registro.

## Resultados principales

Estimación con IC 95 % por bootstrap (10.000 réplicas, semilla 38); detalles en la sección 5 del notebook.

| Sistema | WNC test SARI | WNC edit-F1 | XL-Sum SUBJ SARI (n = 25) | MBBMD cobertura de marcas |
|---|---|---|---|---|
| identidad (copiar) | 31,8 [31,8; 31,9] | 0,000 | 25,3 [20,8; 28,7] | — |
| A | **67,1** [65,4; 68,8] | **0,640** [0,610; 0,670] | **56,8** [44,5; 65,7] | **0,264** [0,148; 0,404] |
| B | 42,5 [40,9; 44,3] | 0,089 [0,069; 0,110] | 43,6 [33,6; 55,5] | 0,019 [0,000; 0,056] |
| C | 47,5 [45,9; 49,1] | 0,317 [0,289; 0,345] | 44,8 [31,8; 58,7] | 0,170 [0,054; 0,308] |

- **B1:** macro-F1 de 0,699 [0,678; 0,721] en el test oficial multilingüe de CheckThat! 2025, con el evaluador oficial. Supera al baseline oficial en 8 de 9 archivos.
- **Figuras y tablas del informe:** en [`artifacts/figures/E10/`](artifacts/figures/E10/).

## Estructura del repositorio

```text
proyecto_nlp.ipynb      notebook único: 0 configuración · 1 datos · 2 preprocesamiento · 3 modelado · 4 evaluación · 5 análisis
MASTER_PLAN.md          plan, decisiones (§8.1) y registro de ejecución (§9)
README.md
requirements.txt        versiones fijas de los paquetes (sobre PyTorch 2.13.0)
requirements-lock.txt   pip freeze del entorno real (referencia exacta)
infra/pod.ps1           control del pod de RunPod desde Windows (solo para el entorno original)
infra/publicar_datos.py arma el zip de datos de forma reproducible (y lo sube a Hugging Face)
infra/verificar_d34.py  prueba de que las docstrings no cambiaron lógica ni claves (D34; con registro_docstrings.py)
informe/                artículo: borradores y diagramas de flujo
references/             documentos del curso
anotaciones/            guías y evidencia de las referencias de XL-Sum (CM02)
data/raw/               datos originales descargados ............................ en el zip de datos
data/processed/         datos preparados (E02) ...................................... en el zip de datos
artifacts/models/       pesos de B1 y A ........................................... en Hugging Face
artifacts/predictions/  salidas por oración de E07–E09 (con textos) ................. en el zip de datos
artifacts/metrics/      tablas de métricas, congelaciones y manifiestos (en Git)
artifacts/figures/      figuras y tablas del informe (en Git)
```

Cada carpeta de `artifacts/` y `data/processed/` lleva un `manifest.json` con el sha256 de cada archivo. Las celdas lo verifican antes de reutilizar nada. Los nombres terminan en una clave (p. ej., `E05-b1-55502714e5ae`) calculada a partir del código, los datos y la configuración: si algo cambia, cambia la clave y no se reutiliza.

## Datos

| Conjunto | Uso | Fuente (versión fija) | Licencia |
|---|---|---|---|
| CheckThat! 2025 Task 1 | B1: entrenamiento, umbral y test oficial | GitLab `checkthat_lab/clef2025-checkthat-lab`, task1 @ `ca6c69e0` | CC BY-NC-SA 4.0 |
| WNC (Wiki Neutrality Corpus) | A: entrenamiento; B y C: ejemplos; test de A, B y C | `bias_data.zip` de `rpryzant/neutralizing-bias` | MIT |
| MBBMD v2.0.0 | Evaluación en español (proxy D29) | Zenodo, doi:10.5281/zenodo.19160881 | CC BY 4.0 |
| XL-Sum (español) | Evaluación integrada (50 oraciones de test) | `csebuetnlp/xlsum` @ `30fece42`, `data/spanish` | CC BY-NC-SA 4.0 |

- **Zip de datos (D35):** [`proyecto_nlp_datos.zip`](https://huggingface.co/datasets/santiandres33/proyecto-nlp-datos), unos 260 MB. Incluye los datos originales y procesados, las anotaciones, las predicciones de test y una copia del notebook. Se descomprime en la raíz del repositorio. Lo arma de forma reproducible `infra/publicar_datos.py`, y su `manifiesto_zip.json` lista el sha256 de cada archivo.
- **Descarga desde el notebook:** las celdas 1.1a–1.1c descargan los originales desde sus fuentes y verifican sus checksums. Las secciones 1–2 los transforman.
- **Licencias:** los derivados de CheckThat! y XL-Sum conservan su licencia CC BY-NC-SA 4.0, que exige uso no comercial y compartir igual.

## Pesos entrenados

Están en Hugging Face, en repositorios públicos (D22, D32). Los comandos de descarga están en «Instalación», paso 4.

| Modelo | Repositorio | Carpeta local esperada |
|---|---|---|
| B1 | `santiandres33/proyecto-nlp-b1` | `artifacts/models/E05-b1-55502714e5ae` |
| A | `santiandres33/proyecto-nlp-a` | `artifacts/models/E06-a-84c08f9fba0c` |

Qwen2.5-7B-Instruct (revisión `a09a3545`) y los modelos de B5 se descargan solos desde Hugging Face, con la revisión fijada en el notebook.

## Hardware y tiempos

- **Hardware usado:**
  - Nube (RunPod): GPU NVIDIA RTX PRO 4000 Blackwell de 24 GB (bf16 nativo), 10 vCPU y 29 GiB de RAM, con la imagen `runpod/pytorch:2.2.0-cu1281-torch2130-ubuntu2404`.
  - Estación de trabajo local: 64 GB de RAM y GPU NVIDIA RTX A2000 de 12 GB.
- **Software:** Python 3.12.3, PyTorch 2.13.0 + CUDA 12.9.
- **Tiempos:** los de la tabla se midieron en los pods de RunPod, en las ejecuciones registradas en `MASTER_PLAN.md`, §9.
- **Mínimo recomendado:** GPU con al menos 20 GB y bf16, y unos 30 GB de disco. Qwen 7B en bf16 ocupa unos 15 GB en memoria y otros tantos en la caché de Hugging Face; los datos y los pesos de B1 y A suman unos 3 GB.

| Parte (sección del notebook) | Tiempo de GPU medido |
|---|---|
| Segmentación de XL-Sum (2.5b) | 10 min |
| Prueba de concepto de B con Qwen (3.1c–3.1e) | 6 min |
| Entrenamiento de B1, 8 épocas (3.2d) | 7 min |
| Entrenamiento de A, 5 épocas (3.3c) | 11 min |
| B y C en WNC dev con k ∈ {4, 8, 16} (3.4c–3.4d) | 82 min |
| B5 en dev y rutas de B1 en val (3.5c–3.5d) | 6 min |
| Test: B1, A, B y C en WNC, MBBMD y XL-Sum, y B5 (4.2a–4.2i) | 2,5 h |
| Análisis, figuras y tablas (sección 5, sin GPU) | 3 min |
| **Todo desde cero** | **unas 4,4 h de cómputo** (≈ 2,50 USD a 0,57 USD/h) |

## Instalación

1. Clonar el repositorio y entrar en la carpeta. Todas las rutas del notebook son relativas a ella (`PROJECT_ROOT`).
   ```bash
   git clone https://github.com/santiandres33/proyecto-nlp.git
   cd proyecto-nlp
   ```
2. Tener Python 3.12 y PyTorch 2.13.0 con CUDA. En RunPod vienen en la imagen indicada arriba.
3. Instalar los paquetes. Es lo que hace la celda 0.0 del notebook, una vez por máquina:
   ```bash
   pip install -r requirements.txt
   pip install --no-deps "easse @ git+https://github.com/feralvam/easse.git@6a4352ec299ed03fda8ee45445ca43d9c7673e89"
   ```
   EASSE se instala sin dependencias a propósito: sus dependencias declaradas romperían las versiones fijadas. Para replicar el entorno exacto, `requirements-lock.txt` tiene el `pip freeze` del pod.
4. Datos y pesos, para no recalcular. Desde la raíz del repositorio, con `hf`, la herramienta de línea de comandos que instala `huggingface-hub` en el paso 3:
   ```bash
   # Zip de datos (unos 260 MB): recrea data/, artifacts/predictions/ y anotaciones/
   hf download santiandres33/proyecto-nlp-datos proyecto_nlp_datos.zip --repo-type dataset --local-dir .
   unzip -o proyecto_nlp_datos.zip
   # Pesos de B1 y A (unos 1,1 GB cada uno)
   hf download santiandres33/proyecto-nlp-b1 --local-dir artifacts/models/E05-b1-55502714e5ae
   hf download santiandres33/proyecto-nlp-a  --local-dir artifacts/models/E06-a-84c08f9fba0c
   ```
   - `-o` sobrescribe sin preguntar los archivos de `anotaciones/` que ya trae el repositorio; son los mismos. En Windows, `tar -xf proyecto_nlp_datos.zip` hace lo mismo.
   - El zip deja también en la raíz `DATOS.md` (fuentes y licencias), `manifiesto_zip.json` y `transformacion/` (copia del notebook). Git los ignora.

## Ejecución

- **Un solo notebook:** `proyecto_nlp.ipynb`. Sus secciones van en orden, de 0 a 5: configuración, datos, preprocesamiento, modelado, evaluación y análisis. No se usa *Run All*, porque cada sección empieza con el orden de celdas que necesita.
- **Orden:** el notebook se ejecutó por etapas (E01–E10), cada una con kernel limpio y su orden de dependencias, indicado al inicio de cada sección; el registro está en `MASTER_PLAN.md`, §9. Las salidas guardadas son las de esas ejecuciones oficiales. Para repetir una sección, se ejecutan primero sus dependencias en ese orden.
- **Celdas del entorno original:** 0.5–0.6 (prueba de que lo que un pod escribe en el volumen lo lee intacto otro pod; ver el protocolo de la sección 0) y 3.2f y 3.3e (respaldo en Hugging Face, que piden un token) solo tienen sentido en el entorno original; no hace falta ejecutarlas para reproducir los resultados.
- **Reutilización:** cada celda costosa reutiliza su artefacto si existe y su clave coincide, con el manifiesto verificado. Así no se reentrena ni se regenera nada. Si falta el artefacto, la celda lo recalcula y lo guarda en una carpeta con su clave.
- **Solo figuras y tablas, sin GPU:** 0.1 → 0.4a → 5.7a … 5.7g regenera F1–F7 y T1–T6 a partir de las tablas congeladas de `artifacts/metrics/`, que están en Git. T6 necesita además las predicciones del zip. Las longitudes de los textos (F1b–F1d, en `artifacts/figures/E02/`) salen de 1.4b, con los datos del zip y el estilo de figuras que fija 5.7a: 0.1 → 0.4a → 5.7a → 1.1a → 1.1b → 1.1c → 1.2a → 1.2b → 1.4a → 1.4b. Sin 5.7a, salen con el estilo por defecto de matplotlib: mismo contenido, pero no idénticas byte a byte. Los IC de 5.1–5.6 siguen el orden indicado al inicio de la sección 5.
- **Test:** se ejecutó una sola vez (E09), con todo lo ajustable fijado antes en dev. Sus resultados oficiales están congelados en `artifacts/metrics/E09-*`.

## Reproducibilidad

- **Semilla:** `SEED = 38` para `random`, NumPy y PyTorch (sección 0.2), y también para el bootstrap y los ejemplos sorteados.
- **Versiones fijadas:** paquetes, imagen, modelos base y revisiones de Hugging Face. La tabla de entorno registra la GPU y las versiones reales de cada ejecución.
- **Manifiestos y claves:** cada resultado reutilizado se verifica por sha256. En la sección 5, 5.6a vuelve a calcular las tablas y comprueba que coinciden con las congeladas.
- **Docstrings y claves (D34):** las docstrings se escribieron después de generar los artefactos. Para que documentar no cambie las claves, `code_digest` (celda 2.1a) devuelve la huella original registrada en `artifacts/metrics/D34-registro-docstrings/` mientras el código de la función, sin docstrings, no cambie. `infra/verificar_d34.py` lo comprueba.
- **Evidencia (sección 5.9):** pesos recuperados de Hugging Face con archivos y scores idénticos; cada cifra del test se recalcula desde las predicciones guardadas y coincide con E09; tablas y figuras idénticas byte a byte en dos ejecuciones.
- **Límite de la GPU:** algunas operaciones no son reproducibles bit a bit. Por ejemplo, la segmentación SaT en otra GPU cambió 1–2 oraciones por split. Por eso los resultados oficiales son los congelados, y las recomputaciones se comparan con tolerancia.

## Entorno original (RunPod)

El proyecto se ejecutó en pods temporales de RunPod con un *network volume* montado en `/workspace`, y desde VS Code por Remote-SSH. `infra/pod.ps1` crea, prepara y termina los pods desde Windows: `pod start`, `pod status` y `pod stop`. Necesita la variable `RUNPOD_API_KEY` y una clave SSH dedicada. Un pod borra su disco al terminar y solo el volumen persiste; por eso, antes de entrenar, la sección 0 comprobó con dos pods que el volumen conserva intactos los archivos (E01). Nada de esto es necesario para reproducir en otra máquina.
