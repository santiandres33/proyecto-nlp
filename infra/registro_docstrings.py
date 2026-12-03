"""Registro de D34: congela la huella original de cada función del notebook antes de la limpieza.

Las claves de los artefactos aprobados (p. ej. `E05-b1-55502714e5ae`) incluyen una huella del código hecha con
`code_digest` (celda 2.1a), que en Python 3.12 incluye la docstring (co_consts[0]). Para documentar el código sin
cambiar esas claves, `code_digest` devuelve la huella original registrada aquí mientras el código canónico
de la función siga idéntico. Cualquier cambio de lógica cambia la huella canónica, no encuentra el registro y cambia la clave.

El registro guarda la huella original de cada función, indexada por (qualname, huella canónica). La huella canónica
recorre las instrucciones con sus argumentos resueltos, así que no cambia al añadir o editar docstrings (ni siquiera
cuando añadir una docstring reordena los índices de co_consts). El script falla si un índice es ambiguo.

Uso, desde la raíz del repositorio y con el notebook ANTERIOR a la limpieza:
    python infra/registro_docstrings.py proyecto_nlp.ipynb
"""
from __future__ import annotations

import dis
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


def canonical_digest(code) -> bytes:
    """Huella del código que no depende de las docstrings (propia ni anidadas).

    Recorre las instrucciones con sus argumentos ya resueltos (valores, no índices de co_consts): así no la alteran
    ni la docstring, que ninguna instrucción carga, ni el cambio de índices que provoca añadirla.
    """
    def value(arg):
        if inspect.iscode(arg):
            return canonical_digest(arg).hex()
        if isinstance(arg, frozenset):
            return "frozenset" + repr(sorted(repr(x) for x in arg))
        return repr(arg)
    parts = [repr((code.co_argcount, code.co_posonlyargcount, code.co_kwonlyargcount, code.co_names, code.co_varnames,
                   code.co_freevars, code.co_cellvars))]
    parts += [f"{ins.opname} {value(ins.argval)}" for ins in dis.get_instructions(code)]
    return hashlib.sha256("\n".join(parts).encode()).digest()


def original_digest(code) -> bytes:
    """`code_digest` tal como era antes de D34: incluye las docstrings (co_consts) y los índices del bytecode."""
    parts = [code.co_code, repr(code.co_names).encode(), repr(code.co_varnames).encode()]
    parts += [original_digest(c) if inspect.iscode(c) else repr(c).encode() for c in code.co_consts]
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


EXCLUDED: set[str] = set()


def has_set_constant(code) -> bool:
    """True si la función (o una anidada) tiene un frozenset entre sus constantes, cuyo repr cambia entre procesos."""
    return any(isinstance(c, (set, frozenset)) or (inspect.iscode(c) and has_set_constant(c)) for c in code.co_consts)


def build_registry(nb_path: Path) -> dict:
    """Registro {(qualname, huella canónica): huella original} de las funciones del notebook.

    Raises:
        ValueError: si un mismo índice tiene dos huellas originales distintas (registro ambiguo).
    """
    entries: dict[tuple[str, str], str] = {}
    for code in notebook_functions(nb_path):
        if has_set_constant(code):  # su huella original depende de PYTHONHASHSEED: no se puede congelar
            EXCLUDED.add(code.co_qualname)
            continue
        key = (code.co_qualname, canonical_digest(code).hex())
        digest = original_digest(code).hex()
        if key in entries and entries[key] != digest:
            raise ValueError(f"registro ambiguo: {key[0]}")
        entries[key] = digest
    return entries


if __name__ == "__main__":
    nb_path = Path(sys.argv[1]).resolve()
    registry = build_registry(nb_path)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    data = {"descripcion": "Docstrings anteriores a la limpieza (D34); las usa code_digest en 2.1a.",
            "notebook_sha256": hashlib.sha256(nb_path.read_bytes()).hexdigest(), "commit": commit,
            "python": sys.version.split()[0],
            "funciones": [{"qualname": q, "huella_canonica": h, "huella_original": d}
                          for (q, h), d in sorted(registry.items())],
            "excluidas": {"qualnames": sorted(EXCLUDED), "motivo": "constantes frozenset: su huella depende de "
                          "PYTHONHASHSEED; ninguna entra en una clave (lo comprueba infra/verificar_d34.py)"}}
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
