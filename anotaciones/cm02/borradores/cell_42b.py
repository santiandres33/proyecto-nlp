# 4.2b · CM02 en test: Libro 1 a ciegas → propuestas del agente → Libro 2 → ronda 2 → referencias congeladas (guía 2.0 §2)
# Se re-ejecuta tras cada paso (ronda del chat volcada a los libros o respuesta del agente) y avanza hasta donde se
# pueda. No lee la ruta de B1 ni los estratos; no imprime textos de test. El Libro 1 queda sellado (hash) antes de
# pedir propuestas. El agente propone sobre las 50 oraciones sin conocer T1/T2 (mide la coincidencia en T2); el Libro 2
# lleva solo las de destino «agente». Las respuestas del chat se guardan en test_chat.jsonl y su hash entra al congelar.
CM02_TEST_SPLIT, CM02_TEST_PREFIX = "test", "test"
cm02_folder = lambda prefix: sorted(PATHS["metrics"].glob(f"{prefix}*"))
cm02_dirs, sample_dirs = cm02_folder("CM02-guia-"), cm02_folder("E09-muestra-xlsum-")
assert len(cm02_dirs) == 1, "falta la congelación de la guía 2.0 (4.1k)"
assert len(sample_dirs) == 1, "falta la muestra de test (4.2a)"
for folder in cm02_dirs + sample_dirs:
    assert (verify_manifest(folder / MANIFEST_NAME)["estado"] == "ok").all(), f"{folder.name} alterada"
cm02_freeze = read_json(cm02_dirs[0] / "congelacion.json")
assert sha256_file(GUIDE2_PATH) == cm02_freeze["guia_2_sha256"], "la guía 2.0 cambió después de congelarla"
assert code_fingerprint(CM02_CODE) == cm02_freeze["code_fingerprint"], "el código de CM02 cambió tras congelarlo"
test_ids = read_json(sample_dirs[0] / "muestra_test_ids.json")
assert test_ids["cm02_congelacion"] == cm02_freeze["key"] and ids_hash(pd.Series(test_ids["sample_ids"])) == \
    test_ids["ids_hash"], "la muestra no corresponde a esta congelación"
test_text = pd.read_parquet(PATHS["processed"] / E02_ARTIFACTS["xlsum"] / "xlsum_oraciones.parquet",
                            filters=[("split", "==", CM02_TEST_SPLIT)], columns=["sample_id", "text"])
test_text = test_text.set_index("sample_id")["text"]
test_rows = [{"sample_id": s, "x": test_text[s]} for s in test_ids["sample_ids"]]
del test_text
test_file = lambda name: CM02_DIR / f"{CM02_TEST_PREFIX}_{name}"
test_record = read_json(test_file("registro.json")) if test_file("registro.json").exists() else {}
status, test_refs, test_val, test_r2, test_props, test_props_all, test_items = "", None, None, None, [], [], []

# Paso 1 · Libro 1 (investigador, a ciegas): T1, T2 y control
if not test_file("libro1.xlsx").exists():
    build_blind_book(test_rows, test_file("libro1.xlsx"))
    print(f"Libro 1 creado: {test_file('libro1.xlsx')} ({len(test_rows)} oraciones)")
test_blind, test_b1_problems, test_b1_minutes = load_blind_book(test_file("libro1.xlsx"), test_rows)
print("Libro 1:", test_blind["estado"].value_counts().to_dict(), "| destino:",
      test_blind["destino"].value_counts().to_dict(), "| control:", int(test_blind["control"].sum()),
      "| minutos:", test_b1_minutes)
if not test_blind["estado"].isin(["OK", "AVISO"]).all():
    status = "Libro 1 incompleto o con ERROR: complétalo o corrígelo (todavía a ciegas) y vuelve a ejecutar 4.2b"
    with pd.option_context("display.max_colwidth", 120):
        print(test_b1_problems.to_string(index=False))

# Paso 2 · Sello del Libro 1 (antes de cualquier propuesta) y lote del agente
if not status:
    seal = {"libro1_sha256": sha256_file(test_file("libro1.xlsx")), "ids_hash": test_ids["ids_hash"],
            "cm02_congelacion": cm02_freeze["key"]}
    if not test_file("libro1_sello.json").exists():
        write_json_atomic({**seal, "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                          test_file("libro1_sello.json"))
        print("Libro 1 sellado:", seal["libro1_sha256"][:12])
    sealed = read_json(test_file("libro1_sello.json"))
    assert all(sealed[k] == v for k, v in seal.items()), "el Libro 1 cambió después de sellarlo: no se acepta"
    test_props_all, message = agent_batch(CM02_TEST_PREFIX, test_rows, test_record, folder=CM02_DIR, blind=True)
    print(message)
    if test_props_all is None:
        status = f"falta la respuesta del agente al prompt {test_file('prompt.md').name}"
    else:
        by_id = {p["sample_id"]: p for p in test_props_all}
        test_items = [{"sample_id": b["sample_id"], "x": b["x"]} for b in test_blind.to_dict("records")
                      if b["destino"] == "agente"]
        test_props = [by_id[it["sample_id"]] for it in test_items]

# Paso 3 · Libro 2 (validación sí/no) y ronda 2
if not status and test_items:
    if not test_file("validacion.xlsx").exists():
        build_validation_book(test_items, test_props, test_file("validacion.xlsx"))
        print(f"Libro 2 creado: {test_file('validacion.xlsx')} ({len(test_items)} oraciones)")
    test_val, test_v_problems, test_v_minutes = load_validation_book(test_file("validacion.xlsx"), test_items,
                                                                     test_props)
    print("Libro 2:", test_val["estado"].value_counts().to_dict(), "| minutos:", test_v_minutes)
    if (test_val["estado"] == "RONDA_2").any():
        test_r2_items = round2_items(test_val, test_items)
        test_props2, message = agent_batch(CM02_TEST_PREFIX, test_r2_items, test_record, round2=True,
                                           folder=CM02_DIR)
        print(message)
        if test_props2 is None:
            status = f"falta la respuesta del agente al prompt {test_file('prompt_ronda2.md').name}"
        else:
            if not test_file("ronda2.xlsx").exists():
                build_round2_book(test_r2_items, test_props2, test_file("ronda2.xlsx"))
                print(f"Libro de la ronda 2 creado: {test_file('ronda2.xlsx')}")
            test_r2, test_r2_problems = load_round2_book(test_file("ronda2.xlsx"), test_r2_items, test_props2)
            test_v_problems = pd.concat([test_v_problems,
                                         test_r2_problems.assign(mensaje=lambda d: "ronda 2: " + d["mensaje"])])
    issues = test_v_problems[test_v_problems["nivel"] != "PENDIENTE"]
    if len(issues):
        with pd.option_context("display.max_colwidth", 120):
            print(issues.to_string(index=False))
    pending = test_v_problems[test_v_problems["nivel"] == "PENDIENTE"]
    if len(pending):
        print("Pendientes por oración:", pending.groupby("orden")["mensaje"].apply(", ".join).to_dict())

# Paso 4 · Referencias: una por oración; se congelan cuando todas quedan en OK o AVISO
if not status:
    test_refs = assemble_references(test_blind, test_val, test_r2)
    if not test_refs["estado"].isin(["OK", "AVISO"]).all():
        status = f"referencias por estado {test_refs['estado'].value_counts().to_dict()}: completa los libros"
if not status and not test_file("chat.jsonl").exists():
    status = f"falta {test_file('chat.jsonl').name} (registro textual de las respuestas del chat)"
if not status:
    registro = {"libro1_sha256": sealed["libro1_sha256"], "chat_sha256": sha256_file(test_file("chat.jsonl")),
                **test_record.get("sha256", {}),
                **{f"{name}_sha256": sha256_file(test_file(f"{name}.xlsx")) for name in ("validacion", "ronda2")
                   if test_file(f"{name}.xlsx").exists()}}
    fields = ["sample_id", "x", "referencia", "caso", "reference_type", "origen_referencia", "marcas_finales",
              "origen_marcas", "control", "sin_marcas_validas", "estado"]
    frozen = {"cm02_congelacion": cm02_freeze["key"], "muestra": sample_dirs[0].name,
              "muestra_ids_hash": test_ids["ids_hash"], "guia_2_sha256": cm02_freeze["guia_2_sha256"],
              "code_fingerprint": cm02_freeze["code_fingerprint"], "agent_model": CM02_AGENT_MODEL,
              "registro": registro,
              "tasas": process_rates(test_val, test_refs) if test_val is not None else None,
              "control": control_metrics(test_blind, test_refs, test_props_all),
              "agente": agent_metrics(test_blind, test_refs, test_props_all),
              "referencias": test_refs[fields].to_dict("records")}
    frozen = json.loads(json.dumps(frozen, default=int))
    REFS_KEY = hashlib.sha256(json.dumps(frozen, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    REFS_DIR = PATHS["metrics"] / f"CM02-referencias-test-{REFS_KEY[:12]}"
    others = [d.name for d in cm02_folder("CM02-referencias-test-") if d != REFS_DIR]
    assert not others, f"ya hay referencias de test congeladas con otra clave ({others}): no se sustituyen"
    if (REFS_DIR / MANIFEST_NAME).exists():
        assert (verify_manifest(REFS_DIR / MANIFEST_NAME)["estado"] == "ok").all(), "referencias alteradas"
        print(f"Referencias de test ya congeladas (manifiesto verificado): {REFS_DIR}")
    else:
        REFS_DIR.mkdir(parents=True, exist_ok=True)
        write_json_atomic({**frozen, "key": REFS_KEY}, REFS_DIR / "referencias.json")
        write_manifest(REFS_DIR, ["referencias.json"],
                       {"stage": "CM02", "kind": "referencias_test", "key": REFS_KEY, "host": SERVER_ID,
                        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        print(f"Referencias de test congeladas: {REFS_DIR}")
    print("Casos:", test_refs["caso"].value_counts().to_dict(), "| origen:",
          test_refs["origen_referencia"].value_counts().to_dict())
    print("Tasas:", json.dumps(frozen["tasas"], ensure_ascii=False))
    print("Control:", json.dumps({k: v for k, v in frozen["control"].items() if k != "detalle"}, ensure_ascii=False))
    print("Agente:", json.dumps(frozen["agente"], ensure_ascii=False))
    status = f"OK: {len(test_refs)} referencias congeladas en {REFS_DIR.name}"
print(f"4.2b {status}")
