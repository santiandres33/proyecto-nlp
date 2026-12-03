"""CM02 en el notebook: sustituye 4.1h y 4.1i (solo si siguen como se insertaron), actualiza el markdown de CM02 e
inserta 4.1k (después de 4.1j) y 4.2b (después de 4.2a). No toca ninguna otra celda; escritura atómica."""
import hashlib, json, os, secrets, sys

NB = sys.argv[1] if len(sys.argv) > 1 else "/workspace/proyecto/proyecto_nlp.ipynb"
S = "/workspace/proyecto/anotaciones/cm02/borradores"
raw = open(NB, encoding="utf-8").read()
nb = json.loads(raw)
assert json.dumps(nb, indent=1, ensure_ascii=False) + "\n" == raw, "formato JSON distinto del esperado"
src = lambda c: "".join(c["source"])
read = lambda name: open(f"{S}/{name}", encoding="utf-8").read().rstrip("\n")
before = [json.dumps(c, sort_keys=True) for c in nb["cells"]]
ids = {c.get("id") for c in nb["cells"]}


def new_id():
    while (k := secrets.token_hex(4)) in ids:
        pass
    ids.add(k)
    return k


def lines(text):
    parts = text.split("\n")
    return [p + "\n" for p in parts[:-1]] + [parts[-1]]


def only(pred, what):
    found = [c for c in nb["cells"] if pred(c)]
    assert len(found) == 1, (what, len(found))
    return found[0]


assert not any(src(c).startswith(("# 4.1k", "# 4.2b")) for c in nb["cells"]), "4.1k o 4.2b ya existen"
for prefix, name in (("# 4.1h", "cell_41h.py"), ("# 4.1i", "cell_41i.py")):
    c = only(lambda c: c["cell_type"] == "code" and src(c).startswith(prefix), prefix)
    assert src(c) == read(f"{name}.orig"), f"{prefix} cambió desde que se extrajo: revisar a mano"
    c["source"], c["outputs"], c["execution_count"] = lines(read(name)), [], None
md = only(lambda c: c["cell_type"] == "markdown" and src(c).startswith("#### Referencias de XL-Sum según CM02"), "md")
assert src(md) == read("cell_41_cm02_v1.md"), "el markdown de CM02 cambió: revisar a mano"
md["source"] = lines(read("cell_41_cm02.md"))
for anchor, name in (("# 4.1j", "cell_41k.py"), ("# 4.2a", "cell_42b.py")):
    pos = [i for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code" and src(c).startswith(anchor)]
    assert len(pos) == 1, (anchor, pos)
    nb["cells"].insert(pos[0] + 1, {"cell_type": "code", "execution_count": None, "id": new_id(), "metadata": {},
                                    "outputs": [], "source": lines(read(name))})
untouched = [json.dumps(c, sort_keys=True) for c in nb["cells"] if not src(c).startswith(
    ("# 4.1h", "# 4.1i", "# 4.1k", "# 4.2b", "#### Referencias de XL-Sum según CM02"))]
assert len(untouched) == len(before) - 3 and all(u in before for u in untouched), "cambió otra celda"
out = json.dumps(nb, indent=1, ensure_ascii=False) + "\n"
tmp = NB + ".tmp"
open(tmp, "w", encoding="utf-8").write(out)
os.replace(tmp, NB)
print(f"{len(before)} → {len(nb['cells'])} celdas; sha256 {hashlib.sha256(out.encode()).hexdigest()[:12]}")
for i, c in enumerate(nb["cells"]):
    if src(c).startswith(("#### Referencias de XL-Sum", "# 4.1h", "# 4.1i", "# 4.1j", "# 4.1k", "### 4.2", "# 4.2",
                          "## 5")):
        print(f"  {i:3d} {src(c).splitlines()[0][:80]}")
