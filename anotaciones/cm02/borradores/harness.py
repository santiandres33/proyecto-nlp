"""Arnés no oficial: ejecuta en un proceso aparte las celdas de definiciones que necesitan las celdas de CM02
(0.1, 0.4a, 2.1a, 2.3a, 4.1a, 4.1d, 4.1e) leyendo el notebook guardado, sin modificarlo."""
import contextlib, hashlib, io, json, os

PROJECT = "/workspace/proyecto"
CELLS = ("# 0.1 ", "# 0.4a", "# 2.1a", "# 2.3a", "# 4.1a", "# 4.1d", "# 4.1e")


def cell(nb, prefix):
    found = ["".join(c["source"]) for c in nb["cells"]
             if c["cell_type"] == "code" and "".join(c["source"]).startswith(prefix)]
    assert len(found) == 1, (prefix, len(found))
    return found[0]


def load_namespace(extra=()):
    os.chdir(PROJECT)
    nb = json.load(open("proyecto_nlp.ipynb", encoding="utf-8"))
    g = {"__name__": "harness", "E03_CHECKS": {}}  # lo define 4.1b, que no hace falta aquí
    log = io.StringIO()
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        for prefix in CELLS + tuple(extra):
            exec(compile(cell(nb, prefix), f"<celda {prefix}>", "exec"), g)
    g["_log"] = log.getvalue()
    return g
