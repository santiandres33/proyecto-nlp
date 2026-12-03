"""Simulación de 4.1k + 4.2b con 8 oraciones de VAL (nunca test) en carpetas temporales: recorre todos los pasos."""
import json, sys, tempfile
from pathlib import Path
S = "/workspace/proyecto/anotaciones/cm02/borradores"
sys.path.insert(0, S)
import harness

g = harness.load_namespace()
for name in ("cell_41h.py", "cell_41i.py", "cell_41j.py"):
    exec(compile(open(f"{S}/{name}", encoding="utf-8").read(), name, "exec"), g)
k_src = open(f"{S}/cell_41k.py", encoding="utf-8").read()
b_src = open(f"{S}/cell_42b.py", encoding="utf-8").read().replace(
    'CM02_TEST_SPLIT, CM02_TEST_PREFIX = "test", "test"', 'CM02_TEST_SPLIT, CM02_TEST_PREFIX = "val", "test"')
run = lambda: exec(compile(b_src, "4.2b", "exec"), g)
try:
    exec(compile(k_src, "4.1k", "exec"), g)
    raise RuntimeError("debía pararse sin piloto")
except AssertionError as e:
    print("4.1k sin piloto → se para:", e)
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / "metrics").mkdir(), (tmp / "cm02").mkdir()
    g["PATHS"] = {**g["PATHS"], "metrics": tmp / "metrics"}
    g["pilot_refs"] = g["pilot_refs"].assign(estado="OK")
    exec(compile(k_src, "4.1k", "exec"), g)  # con el CM02_DIR real (lee el registro del piloto)
    exec(compile(k_src, "4.1k", "exec"), g)  # reutiliza
    g["CM02_DIR"] = tmp / "cm02"
    pd, read_json = g["pd"], g["read_json"]
    xs = pd.read_parquet(g["PATHS"]["processed"] / g["E02_ARTIFACTS"]["xlsum"] / "xlsum_oraciones.parquet",
                         filters=[("split", "==", "val")], columns=["sample_id", "text", "candidate"])
    ids = xs[xs["candidate"]].sort_values("sample_id")["sample_id"].iloc[1000:1008].tolist()
    text = dict(zip(xs["sample_id"], xs["text"]))
    sd = g["PATHS"]["metrics"] / "E09-muestra-xlsum-simulada000"
    sd.mkdir()
    g["write_json_atomic"]({"sample_ids": ids, "ids_hash": g["ids_hash"](pd.Series(ids)), "n": 8,
                            "cm02_congelacion": g["CM02_KEY"]}, sd / "muestra_test_ids.json")
    g["write_manifest"](sd, ["muestra_test_ids.json"], {"stage": "E09"})
    f = lambda name: g["CM02_DIR"] / f"test_{name}"
    word = lambda s: next(w for w in s.replace(",", " ").split() if w.isalpha() and w.islower() and len(w) > 3)
    print("== 1"); run()
    t2 = ["si", "si", "si", "no", "si", "no", "si", "no"]
    g["answer_book"](f("libro1.xlsx"), {
        "T1_hechos": {i: {"hay_hechos": "si"} for i in range(8)},
        "T2_valoracion": {i: {"hay_valoracion_autor": v} for i, v in enumerate(t2)},
        "C_control": {i: {"hay_marcas": "si", "marcas_control": word(text[ids[i]])} for i in (0, 2, 6)}})
    print("== 2"); run()
    items = g["test_items"]
    assert len(items) == 5 and f("libro1_sello.json").exists() and f("prompt.md").exists()
    props = [{"sample_id": it["sample_id"], "marcas": [word(it["x"])], "ref_libre": it["x"].replace(word(it["x"]) + " ", "", 1)}
             if j < 2 else {"sample_id": it["sample_id"], "marcas": [], "ref_libre": ""} for j, it in enumerate(items)]
    f("propuestas_ronda1.json").write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    g["write_json_atomic"]({"sha256": {"prompt": g["sha256_file"](f("prompt.md")),
                                       "propuestas_ronda1": g["sha256_file"](f("propuestas_ronda1.json"))}},
                           f("registro.json"))
    print("== 3"); run()
    g["answer_book"](f("validacion.xlsx"), {
        "V1_marcas": {0: {"ok_1": "si", "falta": "no", "borrado_vale": "si"},
                      1: {"ok_1": "si", "falta": "no", "borrado_vale": "no"},
                      2: {"falta": "no"}, 3: {"falta": "no"}, 4: {"falta": "no"}},
        "V2_libre": {1: {"libre_vale": "no", "notas": "simulación: rechazada"}}})
    print("== 4"); run()
    assert f("prompt_ronda2.md").exists()
    f("propuestas_ronda2.json").write_text(json.dumps([{"sample_id": items[1]["sample_id"],
                                                        "ref_libre": props[1]["ref_libre"]}]), encoding="utf-8")
    rec = read_json(f("registro.json"))
    rec["sha256"].update(prompt_ronda2=g["sha256_file"](f("prompt_ronda2.md")),
                         propuestas_ronda2=g["sha256_file"](f("propuestas_ronda2.json")))
    g["write_json_atomic"](rec, f("registro.json"))
    print("== 5"); run()
    g["answer_book"](f("ronda2.xlsx"), {"R2_libre": {0: {"libre_vale": "si"}}})
    print("== 6"); run()
    refs_dirs = sorted(g["PATHS"]["metrics"].glob("CM02-referencias-test-*"))
    frozen = read_json(refs_dirs[0] / "referencias.json")
    assert len(refs_dirs) == 1 and [r["sample_id"] for r in frozen["referencias"]] == ids
    print("== 7"); run()
    g["answer_book"](f("libro1.xlsx"), {"T1_hechos": {0: {"notas": "cambio"}}})
    try:
        run()
        raise RuntimeError("debía fallar")
    except AssertionError as e:
        print("== 8 se para:", e)
print("SIMULACIÓN OK")
