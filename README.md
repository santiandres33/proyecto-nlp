# Proyecto NLP · Fase 1

Detección de subjetividad a nivel de oración (B1) y comparación de tres estrategias de rescate por edición (A, B y C), con auditoría independiente (B5). La especificación, las decisiones y el estado de cada etapa están en [`MASTER_PLAN.md`](MASTER_PLAN.md).

> Esqueleto creado en E01. Las secciones marcadas *por completar* se llenan solo con evidencia real.

## Estructura de carpetas

```text
MASTER_PLAN.md          plan operativo, decisiones y registro de etapas
proyecto_nlp.ipynb      notebook único del proyecto
README.md
requirements.txt        versiones fijas sobre la imagen de RunPod
.gitignore
infra/pod.ps1           control del pod de RunPod desde el PC (start, stop, status, migrate)
references/             documentos académicos originales (solo lectura)
data/raw/               datos originales descargados (fuera de Git)
data/processed/         datos preparados (fuera de Git)
artifacts/models/       pesos y tokenizadores entrenados (fuera de Git)
artifacts/predictions/  predicciones completas (fuera de Git)
artifacts/metrics/      métricas y tablas de resultados
```

## Entorno de ejecución (RunPod)

Todo el proyecto vive en un *network volume* de RunPod montado en `/workspace` (`/workspace/proyecto`). Los pods (servidores con GPU) son temporales: se crean al empezar a trabajar y se terminan al acabar; el volumen persiste. El código tiene respaldo en un repositorio privado de GitHub.

- **Imagen:** `runpod/pytorch:2.2.0-cu1281-torch2130-ubuntu2404` (Secure Cloud, datacenter `EU-RO-1`, Rumanía).
- **GPU:** la primera disponible, en orden de precio, entre RTX A4500 (20 GB), RTX 4000 Ada (20 GB), RTX PRO 4000 (24 GB), L4 (24 GB), RTX PRO 4500 (32 GB) y RTX 4090 (24 GB); entre 0,25 y 0,89 USD/h. La GPU real de cada ejecución queda en la tabla de entorno del notebook; la GPU de las etapas comparativas se fija en E04/E07.

### Preparación (una sola vez, en el PC con Windows)

1. Cuenta de RunPod con crédito y clave de la API en la variable de entorno de usuario `RUNPOD_API_KEY` (nunca en archivos).
2. Network volume `proyecto-nlp` en el datacenter indicado en `infra/pod.ps1`.
3. Clave SSH dedicada `~/.ssh/runpod_ed25519`, sin contraseña y solo para RunPod. Se crea desde Git Bash con `ssh-keygen -t ed25519 -f ~/.ssh/runpod_ed25519 -N "" -C runpod-proyecto-nlp`; desde PowerShell, las comillas vacías pueden quedar como contraseña literal. `pod start` registra la clave pública en RunPod si falta. Si se le pone contraseña, hay que cargarla en el ssh-agent de Windows.
4. VS Code con las extensiones **Remote - SSH**, **Python** y **Jupyter**.
5. Copiar `infra/pod.ps1` a `$HOME\runpod\pod.ps1` y definir en el perfil de PowerShell: `function pod { & "$HOME\runpod\pod.ps1" @args }`.

### Cada sesión de trabajo

1. En PowerShell: `pod start`. Crea el pod, apunta el alias SSH `runpod` a su IP y puerto, y lo prepara. Si no hay capacidad, reintenta cada 15 s hasta 15 minutos sin cobrar nada (`pod start -WaitMin 30` para esperar más).
2. En VS Code: `Remote-SSH: Connect to Host` → `runpod` → abrir `/workspace/proyecto`.
3. En el notebook: elegir el Python que indicó `pod start` y ejecutar la celda 0.0 (paquetes) en cada pod nuevo.
4. Al terminar: guardar, cerrar la ventana remota y `pod stop` (termina el pod; el volumen no se toca). `pod status` muestra si queda algún pod cobrando.

## Instalación

Los paquetes se instalan desde el notebook (celda 0.0) con las versiones fijas de `requirements.txt`. PyTorch viene en la imagen y se fija en esa misma versión.

## Ejecución

- Un solo notebook. Las secciones van en orden: 0 Configuración → 1 Carga de datos → 2 Preprocesamiento → 3 Modelado → 4 Evaluación → 5 Análisis.
- Las rutas son relativas a `PROJECT_ROOT` (la carpeta del notebook). La caché de modelos de Hugging Face está en `/workspace/.cache`, fuera del repositorio.

## Hardware y tiempo de ejecución

*Por completar con evidencia real (E01 y etapas de entrenamiento e inferencia).*

## Pesos entrenados

*Por completar (medio de respaldo y para compartirlos a decidir en E05).*

## Reproducibilidad

- Semilla global `SEED = 38` para `random`, NumPy y PyTorch (CPU y GPU), fijada en la sección 0.2 del notebook.
- Imagen de contenedor y versiones de paquetes fijas; la tabla de entorno de cada etapa registra GPU, CUDA y versiones reales.
- En GPU algunas operaciones no son reproducibles bit a bit; se registran configuración y tolerancias.
