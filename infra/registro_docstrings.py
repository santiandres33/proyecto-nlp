"""Registro de docstrings de D34: congela la docstring de cada función del notebook antes de la limpieza.

Las claves de los artefactos aprobados (p. ej. `E05-b1-55502714e5ae`) incluyen una huella del código hecha con
`code_digest` (celda 2.1a), que en Python 3.12 incluye la docstring (co_consts[0]). Para documentar el código sin
cambiar esas claves, `code_digest` usa la docstring registrada aquí mientras el resto del código de la función siga
idéntico. Cualquier cambio de lógica cambia la huella sin docstrings, no encuentra el registro y cambia la clave.

El registro se indexa por (qualname, huella del código sin docstrings). Guarda también la ausencia de docstring
(None). El script falla si dos funciones con el mismo índice tienen docstrings distintas.

Uso, desde la raíz del repositorio y con el notebook ANTERIOR a la limpieza:
    python infra/registro_docstrings.py proyecto_nlp.ipynb
"""
from __future__ import annotations

import hashlib
import inspect
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "artifacts" / "metrics" / "D34-registro-docstrings"


def has_doc_slot(code) -> bool:
    """True si `code` es de una función definida con def (en Python 3.12, su docstring o None va en co_consts[0])."""
    return bool(code.co_flags & inspect.CO_OPTIMIZED) and not code.co_name.startswith("<")


def digest_without_docstrings(code) -> bytes:
    """Huella como la de `code_digest`, con las docstrings propia y anidadas sustituidas por una marca fija."""
    consts = list(code.co_consts)
    if has_doc_slot(code) and consts:
        consts[0] = "<docstring>"
    parts = [code.co_code, repr(code.co_names).encode(), repr(code.co_varnames).encode()]
    parts += [digest_without_docstrings(c) if inspect.iscode(c) else repr(c).encode() for c in consts]
    return hashlib.sha256(b"".join(parts)).digest()


def notebook_functions(nb_path: Path) -> list:
    """Objetos de código de todas las funciones del notebook, compilando cada celda sin ejecutarla.

    Raises:
        SyntaxError: si alguna celda de código no compila (las líneas mágicas de IPython se omiten).
    """
    notebook = json.loads(nb_path.read_text(encoding="utf-8"))
    found = []

    def walk(code) -> None:
        for const in code.co_consts:
            if inspect.iscode(const):
                if has_doc_slot(const):
                    found.append(const)
                walk(const)

    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        tag = source.split(" ·")[0].lstrip("# ").strip()
        lines = [line for line in source.splitlines() if not line.lstrip().startswith(("%", "!"))]
        walk(compile("\n".join(lines), tag, "exec"))
    return found


def build_registry(nb_path: Path) -> dict:
    """Registro {(qualname, huella sin docstrings): docstring} de las funciones del notebook.

    Raises:
        ValueError: si un mismo índice tiene dos docstrings distintas (registro ambiguo).
    """
    entries: dict[tuple[str, str], str | None] = {}
    for code in notebook_functions(nb_path):
        key = (code.co_qualname, digest_without_docstrings(code).hex())
        if key in entries and entries[key] != code.co_consts[0]:
            raise ValueError(f"registro ambiguo: {key[0]}")
        entries[key] = code.co_consts[0]
    return entries


if __name__ == "__main__":
    nb_path = Path(sys.argv[1]).resolve()
    registry = build_registry(nb_path)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    data = {"descripcion": "Docstrings anteriores a la limpieza (D34); las usa code_digest en 2.1a.",
            "notebook_sha256": hashlib.sha256(nb_path.read_bytes()).hexdigest(), "commit": commit,
            "python": sys.version.split()[0],
            "funciones": [{"qualname": q, "huella_sin_docstring": h, "docstring": d}
                          for (q, h), d in sorted(registry.items())]}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8")
    (OUT_DIR / "registro.json").write_bytes(payload)
    manifest = {"stage": "E10", "kind": "registro_docstrings_D34", "created_utc":
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "files": [{"name": "registro.json", "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}],
                "complete": True}
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(registry)} funciones registradas en {OUT_DIR.relative_to(ROOT)} (notebook {data['notebook_sha256'][:12]}, "
          f"commit {commit[:7]})")
