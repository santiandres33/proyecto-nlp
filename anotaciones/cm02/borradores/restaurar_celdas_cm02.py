"""Repone en proyecto_nlp.ipynb las celdas de CM02 (markdown, 4.1h–4.1k y 4.2b) si al guardar desde VS Code se
perdieron o quedaron en una versión vieja. Solo toca celdas de CM02: inserta las que faltan en su sitio y sustituye
las que difieren de la referencia (anotaciones/cm02/borradores/aplicadas/, versión escrita el 2026-12-03 12:15 UTC).
Comprueba que ninguna otra celda cambia (salidas de E09 incluidas). Escritura atómica.

Uso:  python3 anotaciones/cm02/borradores/restaurar_celdas_cm02.py [--dry-run] [ruta_del_notebook]
Si la sesión de CM02 cambia después una celda (p. ej., 4.1i), actualiza su copia en aplicadas/ antes de usarlo.
"""
import json, os, sys
from pathlib import Path

REF = Path(__file__).resolve().parent / "aplicadas"
args = [a for a in sys.argv[1:] if a != "--dry-run"]
DRY = "--dry-run" in sys.argv
NB = Path(args[0]) if args else Path(__file__).resolve().parents[3] / "proyecto_nlp.ipynb"
CELLS = [  # (archivo de referencia, prefijo, tipo, prefijo de la celda tras la que va)
    ("md_cm02.md", "#### Referencias de XL-Sum según CM02", "markdown", "# 4.1g"),
    ("cell_41h.py", "# 4.1h", "code", "#### Referencias de XL-Sum según CM02"),
    ("cell_41i.py", "# 4.1i", "code", "# 4.1h"),
    ("cell_41j.py", "# 4.1j", "code", "# 4.1i"),
    ("cell_41k.py", "# 4.1k", "code", "# 4.1j"),
    ("cell_42b.py", "# 4.2b", "code", "# 4.2a"),
]
raw = NB.read_text(encoding="utf-8")
nb = json.loads(raw)
assert json.dumps(nb, indent=1, ensure_ascii=False) + "\n" == raw, "formato JSON distinto del esperado"
src = lambda c: "".join(c["source"])
is_cm02 = lambda c: any(src(c).startswith(p) for _, p, _, _ in CELLS)
others_before = [json.dumps(c, sort_keys=True) for c in nb["cells"] if not is_cm02(c)]
ids = {c.get("id") for c in nb["cells"]}


def lines(text):
    parts = text.split("\n")
    return [p + "\n" for p in parts[:-1]] + [parts[-1]]


def new_id():
    k = 0
    while f"cm02{k:04d}" in ids:
        k += 1
    ids.add(f"cm02{k:04d}")
    return f"cm02{k:04d}"


actions = []
for name, prefix, kind, anchor in CELLS:
    ref = (REF / name).read_text(encoding="utf-8").rstrip("\n")
    found = [c for c in nb["cells"] if src(c).startswith(prefix)]
    assert len(found) <= 1, f"{prefix} aparece {len(found)} veces: revisar a mano"
    if found:
        if src(found[0]) != ref:
            found[0]["source"] = lines(ref)
            if kind == "code":
                found[0]["outputs"], found[0]["execution_count"] = [], None
            actions.append(f"sustituida {prefix}")
        continue
    pos = [i for i, c in enumerate(nb["cells"]) if src(c).startswith(anchor)]
    if len(pos) != 1:
        actions.append(f"NO insertada {prefix}: no encuentro una sola celda «{anchor}»")
        continue
    cell = {"cell_type": kind, "id": new_id(), "metadata": {}, "source": lines(ref)}
    if kind == "code":
        cell.update(execution_count=None, outputs=[])
    nb["cells"].insert(pos[0] + 1, cell)
    actions.append(f"insertada {prefix} tras «{anchor}»")
others_after = [json.dumps(c, sort_keys=True) for c in nb["cells"] if not is_cm02(c)]
assert others_after == others_before, "cambió una celda que no es de CM02: no se escribe nada"
if not actions:
    print(f"Nada que reponer: las celdas de CM02 están completas ({len(nb['cells'])} celdas).")
elif DRY:
    print("Simulación (no se escribe):", *actions, sep="\n  ")
else:
    tmp = NB.with_name(NB.name + ".tmp")
    tmp.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, NB)
    print(f"Repuestas ({len(nb['cells'])} celdas):", *actions, sep="\n  ")
