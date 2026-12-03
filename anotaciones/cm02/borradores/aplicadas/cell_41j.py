# 4.1j · CM02: piloto de la guía 2.0 en XL-Sum val (las 7 oraciones de la calibración con T1 = T2 = si): Libro 2 e informe
# Prueba el formato y el flujo (no es control de anclaje: esas oraciones ya se anotaron dos veces). T1 y T2 vienen de
# la segunda pasada de la calibración (4.1f); las propuestas las hizo el agente el 2026-12-03, registradas con hash.
PILOT_PREFIX = "piloto_val"
pilot_record = read_json(CM02_DIR / f"{PILOT_PREFIX}_registro.json")
pilot_rows = read_json(CM02_DIR / f"{PILOT_PREFIX}_filas.json")
pilot_calibration = set(read_json(PATHS["metrics"] / "E03-protocolo-f0cab43fce73" / "protocolo.json")[
    "calibration_val"])
pilot_text = pd.read_parquet(PATHS["processed"] / E02_ARTIFACTS["xlsum"] / "xlsum_oraciones.parquet",
                             filters=[("split", "==", "val")], columns=["sample_id", "text"])
pilot_text = pilot_text.set_index("sample_id")["text"]
assert all(r["sample_id"] in pilot_calibration and pilot_text[r["sample_id"]] == r["x"] for r in pilot_rows), \
    "filas del piloto: deben ser de la calibración de val y con la X de E02"
pilot_props, message = agent_batch(PILOT_PREFIX, pilot_rows, pilot_record, regenerate=False)  # lote cerrado
print(message)
print("Guía 2.0:", "la del piloto" if sha256_file(GUIDE2_PATH) == pilot_record["sha256"]["guia_2_candidata"]
      else "cambió desde el piloto (el prompt del piloto sigue siendo el registrado)")
pilot_book = CM02_DIR / f"{PILOT_PREFIX}_validacion.xlsx"
if not pilot_book.exists():  # nunca se sobrescribe: se valida en Excel siguiendo la guía 2.0 §6
    build_validation_book(pilot_rows, pilot_props, pilot_book)
    print(f"Libro 2 del piloto creado: {pilot_book}")
pilot_val, pilot_problems, pilot_minutes = load_validation_book(pilot_book, pilot_rows, pilot_props)
pilot_r2 = None
if (pilot_val["estado"] == "RONDA_2").any():  # el agente reescribe; después se valida el libro de la ronda 2
    pilot_items = round2_items(pilot_val, pilot_rows)
    pilot_props2, message = agent_batch(PILOT_PREFIX, pilot_items, pilot_record, round2=True, regenerate=False)
    print(message)
    if pilot_props2 is not None:
        pilot_book2 = CM02_DIR / f"{PILOT_PREFIX}_ronda2.xlsx"
        if not pilot_book2.exists():
            build_round2_book(pilot_items, pilot_props2, pilot_book2)
            print(f"Libro de la ronda 2 creado: {pilot_book2}")
        pilot_r2, pilot_r2_problems = load_round2_book(pilot_book2, pilot_items, pilot_props2)
        pilot_problems = pd.concat([pilot_problems,
                                    pilot_r2_problems.assign(mensaje=lambda d: "ronda 2: " + d["mensaje"])])
pilot_blind = pd.DataFrame([{"sample_id": r["sample_id"], "x": r["x"], "destino": "agente", "control": False,
                             "marcas_control": [], "estado": "OK"} for r in pilot_rows])
pilot_refs = assemble_references(pilot_blind, pilot_val, pilot_r2)
print("Estado por oración:", pilot_refs["estado"].value_counts().to_dict(), "| minutos:", pilot_minutes)
with pd.option_context("display.max_colwidth", 100, "display.width", 200):
    print(pilot_refs.assign(orden=range(1, len(pilot_refs) + 1), marcas=pilot_refs["marcas_finales"].map(" | ".join))[
        ["orden", "estado", "caso", "origen_referencia", "marcas", "referencia"]].to_string(index=False))
    pending = pilot_problems[pilot_problems["nivel"] == "PENDIENTE"]
    print("Pendientes por oración:", pending.groupby("orden")["mensaje"].apply(", ".join).to_dict())
    issues = pilot_problems[pilot_problems["nivel"] != "PENDIENTE"]
    if len(issues):
        print(issues.to_string(index=False))
if pilot_refs["estado"].isin(["OK", "AVISO"]).all():
    print("Tasas del proceso:", json.dumps(process_rates(pilot_val, pilot_refs), ensure_ascii=False))
print(f"4.1j OK: piloto con {len(pilot_rows)} oraciones; "
      f"{int(pilot_refs['estado'].isin(['OK', 'AVISO']).sum())} con referencia final")