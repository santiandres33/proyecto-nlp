"""Empaqueta los datos de la entrega en un zip reproducible y, con --subir, lo publica en Hugging Face (D35).

El zip se descomprime en la raíz del repositorio y recrea data/raw, data/processed, artifacts/predictions y
anotaciones. Lleva DATOS.md (fuentes, versiones, licencias y uso) y manifiesto_zip.json (sha256 de cada archivo).
Es byte a byte reproducible: orden fijo, fechas fijas y sin metadatos del sistema.

Uso, desde la raíz del repositorio:
    python infra/publicar_datos.py             # solo arma y verifica el zip (sin red)
    python infra/publicar_datos.py --subir     # además lo sube al repo de datasets (privado hasta la entrega)

El token de Hugging Face (permiso de escritura) se pide sin eco y no se guarda.
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "entrega" / "proyecto_nlp_datos.zip"
REPO_ID = "santiandres33/proyecto-nlp-datos"
INCLUDE = ["data/raw", "data/processed", "artifacts/predictions", "anotaciones"]
EXCLUDE_PARTS = {"borradores", "__pycache__", ".ipynb_checkpoints"}  # borradores de código de CM02: retirados en la entrega (en el historial de Git)
FIXED_DATE = (2026, 12, 3, 0, 0, 0)
NOTEBOOK_COPY = "transformacion/proyecto_nlp.ipynb"  # el «script que transforma los datos» (secciones 1–2)


def sha256_bytes(data: bytes) -> str:
    """sha256 en hexadecimal de un bloque de bytes."""
    return hashlib.sha256(data).hexdigest()


def collect_files() -> list[Path]:
    """Archivos a empaquetar, en orden fijo, sin borradores ni temporales.

    Raises:
        FileNotFoundError: si falta alguna de las carpetas de INCLUDE.
    """
    files = []
    for folder in INCLUDE:
        base = ROOT / folder
        if not base.is_dir():
            raise FileNotFoundError(base)
        files += [p for p in base.rglob("*") if p.is_file() and not EXCLUDE_PARTS & set(p.relative_to(ROOT).parts)
                  and not p.name.endswith(".tmp")]
    return sorted(files, key=lambda p: p.relative_to(ROOT).as_posix())


def datos_md() -> str:
    """Texto de DATOS.md a partir de los manifiestos de los datos crudos (fuente y licencia de cada conjunto)."""
    rows = []
    for name in ("checkthat", "wnc", "mbbmd", "xlsum"):
        manifest = json.loads((ROOT / "data" / "raw" / name / "manifest.json").read_text(encoding="utf-8"))
        rows.append(f"| {name} | {manifest['referencia']} | {manifest['licencia']} |")
    return "\n".join([
        "# Datos del proyecto NLP · Fase 1",
        "",
        "Descomprimir en la raíz del repositorio (junto a `proyecto_nlp.ipynb`). Recrea:",
        "",
        "- `data/raw/`: datos originales tal como se descargaron (celdas 1.1a–1.1c), con su manifiesto de verificación.",
        "- `data/processed/`: datos preparados en E02 (secciones 1–2 del notebook), con manifiesto.",
        "- `artifacts/predictions/`: salidas por oración de A, B, C y B5 en el test de E09 (contienen textos de test).",
        "- `anotaciones/`: guías y evidencia de las referencias silver de XL-Sum (CM02), incluidas las respuestas del investigador.",
        "- `transformacion/proyecto_nlp.ipynb`: copia del notebook; las secciones 1–2 transforman `data/raw` en `data/processed`.",
        "",
        "## Fuentes y licencias",
        "",
        "| Conjunto | Fuente (versión fija) | Licencia |",
        "|---|---|---|",
        *rows,
        "",
        "Los derivados de CheckThat! y XL-Sum (procesados, predicciones y anotaciones de XL-Sum) conservan la licencia "
        "CC BY-NC-SA 4.0 de su fuente: uso no comercial, con atribución y compartir igual. Los de MBBMD (CC BY 4.0) y "
        "WNC (MIT) conservan la suya.",
        "",
        "`manifiesto_zip.json` lista el sha256 de cada archivo del zip.",
        "",
    ])


def build() -> dict:
    """Arma el zip reproducible y devuelve su resumen (archivos, bytes y sha256)."""
    files = collect_files()
    entries = [(p.relative_to(ROOT).as_posix(), p.read_bytes()) for p in files]
    entries.append((NOTEBOOK_COPY, (ROOT / "proyecto_nlp.ipynb").read_bytes()))
    entries.append(("DATOS.md", datos_md().encode("utf-8")))
    manifest = {"archivos": [{"nombre": name, "bytes": len(data), "sha256": sha256_bytes(data)} for name, data in entries]}
    entries.append(("manifiesto_zip.json", json.dumps(manifest, ensure_ascii=False, indent=1).encode("utf-8")))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_name(OUT.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in entries:
            info = zipfile.ZipInfo(name, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)
    tmp.replace(OUT)
    with zipfile.ZipFile(OUT) as archive:  # verificación: cada archivo se lee igual que en disco
        assert archive.testzip() is None
        for item in manifest["archivos"]:
            assert sha256_bytes(archive.read(item["nombre"])) == item["sha256"], item["nombre"]
    return {"zip": OUT.relative_to(ROOT).as_posix(), "archivos": len(entries), "bytes_sin_comprimir":
            sum(len(d) for _, d in entries), "bytes_zip": OUT.stat().st_size, "sha256_zip": sha256_bytes(OUT.read_bytes())}


def upload(summary: dict) -> None:
    """Sube el zip y DATOS.md al repo de datasets (lo crea privado si no existe).

    Raises:
        huggingface_hub.errors.HfHubHTTPError: si el token no tiene permiso de escritura.
    """
    from huggingface_hub import HfApi

    token = getpass.getpass("Token de Hugging Face (permiso de escritura; no se guarda): ")
    api = HfApi(token=token)
    api.create_repo(REPO_ID, repo_type="dataset", private=True, exist_ok=True)
    with zipfile.ZipFile(OUT) as archive:
        readme = archive.read("DATOS.md")
    api.upload_file(path_or_fileobj=readme, path_in_repo="README.md", repo_id=REPO_ID, repo_type="dataset",
                    commit_message="DATOS.md: fuentes, licencias y uso")
    commit = api.upload_file(path_or_fileobj=str(OUT), path_in_repo=OUT.name, repo_id=REPO_ID, repo_type="dataset",
                             commit_message=f"Zip de datos (sha256 {summary['sha256_zip'][:12]})")
    print(f"Subido a https://huggingface.co/datasets/{REPO_ID} (privado hasta la entrega): {commit.commit_url}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--subir", action="store_true", help="subir el zip a Hugging Face tras armarlo")
    args = parser.parse_args()
    summary = build()
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if args.subir:
        upload(summary)
