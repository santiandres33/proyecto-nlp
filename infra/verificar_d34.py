"""Prueba de aceptación de D34: la limpieza de documentación no cambia ni la lógica ni las claves.

Compara el notebook de antes (una revisión de Git) con el de ahora, celda por celda (mismo id):
1. AST sin docstrings ni comentarios: debe ser idéntico, salvo en las celdas autorizadas (--permitir).
2. Huellas: para cada función del notebook actual, el `code_digest` de su celda 2.1a (con el registro de D34) debe
   ser igual al `code_digest` original de la misma función en el notebook de antes. Si todas las huellas coinciden,
   todas las claves de los artefactos coinciden: las claves solo ven el código a través de `code_digest`.

Uso, desde la raíz del repositorio:
    python infra/verificar_d34.py <revisión-de-antes> [--permitir 2.1a ...]
"""
from __future__ import annotations

import argparse
import ast
import dis
import hashlib
import inspect
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "artifacts" / "metrics" / "D34-registro-docstrings" / "registro.json"


def old_digest(code) -> bytes:
    """`code_digest` tal como era antes de D34 (incluye las docstrings)."""
    parts = [code.co_code, repr(code.co_names).encode(), repr(code.co_varnames).encode()]
    parts += [old_digest(c) if inspect.iscode(c) else repr(c).encode() for c in code.co_consts]
    return hashlib.sha256(b"".join(parts)).digest()


def cells(notebook: dict) -> dict[str, tuple[str, str]]:
    """{id de celda: (etiqueta, código sin líneas mágicas)} de las celdas de código."""
    out = {}
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            lines = [line for line in source.splitlines() if not line.lstrip().startswith(("%", "!"))]
            out[cell["id"]] = (source.split(" ·")[0].lstrip("# ").strip(), "\n".join(lines))
    return out


def strip_docstrings(tree: ast.AST) -> str:
    """Volcado del AST sin docstrings (módulo, clases y funciones)."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                node.body = node.body[1:] or [ast.Pass()]
    return ast.dump(tree, include_attributes=False)


def functions(code, found: list) -> list:
    """Objetos de código de las funciones definidas con def, recursivamente."""
    for const in code.co_consts:
        if inspect.iscode(const):
            if const.co_flags & inspect.CO_OPTIMIZED and not const.co_name.startswith("<"):
                found.append(const)
            functions(const, found)
    return found


def new_digest_from(cell_21a: str):
    """`code_digest` de la celda 2.1a actual, con el registro de D34 cargado (sin ejecutar el resto de la celda)."""
    tree = ast.parse(cell_21a)
    defs = [n for n in tree.body if isinstance(n, ast.FunctionDef)
            and n.name in ("has_doc_slot", "canonical_digest", "code_digest")]
    namespace = {"hashlib": hashlib, "inspect": inspect, "dis": dis, "D34_REGISTRY": {
        (e["qualname"], e["huella_canonica"]): e["huella_original"]
        for e in json.loads(REGISTRY.read_text(encoding="utf-8"))["funciones"]}}
    exec(compile(ast.Module(body=defs, type_ignores=[]), "2.1a", "exec"), namespace)
    return namespace["code_digest"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("antes", help="revisión de Git del notebook de antes de la limpieza")
    parser.add_argument("--permitir", nargs="*", default=["0.1", "2.1a"], help="celdas con cambios de código autorizados")
    parser.add_argument("--notebook", default=str(ROOT / "proyecto_nlp.ipynb"), help="notebook de después")
    args = parser.parse_args()
    before = cells(json.loads(subprocess.run(["git", "show", f"{args.antes}:proyecto_nlp.ipynb"], cwd=ROOT,
                                             capture_output=True, text=True, check=True).stdout))
    after = cells(json.loads(Path(args.notebook).read_text(encoding="utf-8")))
    new_digest = new_digest_from(next(src for tag, src in after.values() if tag == "2.1a"))
    logic_changes, digest_changes, compared = [], [], 0
    for cell_id, (tag, src) in after.items():
        if cell_id not in before:
            continue  # celda nueva: no tiene clave aprobada
        old_tag, old_src = before[cell_id]
        if strip_docstrings(ast.parse(src)) != strip_docstrings(ast.parse(old_src)) and tag not in args.permitir:
            logic_changes.append(tag)
        old_funcs = {(c.co_qualname, c.co_firstlineno): c for c in functions(compile(old_src, tag, "exec"), [])}
        old_by_name = {}
        for c in old_funcs.values():
            old_by_name.setdefault(c.co_qualname, []).append(c)
        for code in functions(compile(src, tag, "exec"), []):
            compared += 1
            candidates = old_by_name.get(code.co_qualname, [])
            if tag in args.permitir and not candidates:
                continue
            if not any(new_digest(code) == old_digest(c) for c in candidates):
                digest_changes.append(f"{tag}: {code.co_qualname}")
    print(f"funciones comparadas: {compared}")
    print("celdas con cambios de lógica (fuera de las permitidas):", logic_changes or "ninguna")
    print("funciones con huella distinta:", digest_changes or "ninguna")
    allowed = {f"2.1a: {name}" for name in ("code_digest", "has_doc_slot", "canonical_digest")}
    excluded = set(json.loads(REGISTRY.read_text(encoding="utf-8"))["excluidas"]["qualnames"])
    key_names = set()  # nombres que entran en alguna clave: listas *_CODE y argumentos de code_fingerprint
    for _, src in after.values():
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id.endswith("_CODE") for t in node.targets):
                key_names |= {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)}
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "code_fingerprint":
                key_names |= {n.id for arg in node.args for n in ast.walk(arg) if isinstance(n, ast.Name)}
    assert not excluded & key_names, f"funciones excluidas del registro que entran en claves: {excluded & key_names}"
    tolerated = [d for d in digest_changes if d.split(": ", 1)[1] in excluded]
    if tolerated:
        print("huella distinta tolerada (excluidas del registro y fuera de toda clave):", tolerated)
    digest_changes = [d for d in digest_changes if d not in tolerated]
    assert not logic_changes and set(digest_changes) <= allowed, "D34: la limpieza cambió lógica o claves"
    print("D34 OK: solo cambian docstrings y comentarios; todas las huellas (y por tanto las claves) coinciden")
