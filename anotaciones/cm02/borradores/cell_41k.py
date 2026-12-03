# 4.1k · CM02: congelación de la guía 2.0 y del código de las referencias antes de muestrear test (§3.4.6)
# Se ejecuta una vez, después de validar el piloto (4.1j). La muestra de test (4.2a) exige esta congelación y que la
# guía no haya cambiado. Cambiarla después requiere una decisión del investigador (otro CMxx).
CM02_FREEZE_PREFIX = "CM02-guia-"
assert pilot_refs["estado"].isin(["OK", "AVISO"]).all(), "valida el piloto (4.1j) antes de congelar la guía 2.0"
cm02_protocol = {
    "cm": "CM02", "guia_2": GUIDE2_PATH.name, "guia_2_sha256": sha256_file(GUIDE2_PATH),
    "code_fingerprint": code_fingerprint(CM02_CODE), "agent_model": CM02_AGENT_MODEL, "reference_type": REFERENCE_TYPE,
    "control_max": CONTROL_MAX, "agent_sections": list(AGENT_SECTIONS), "e03_protocolo": "E03-protocolo-f0cab43fce73",
    "piloto": {"registro_sha256": sha256_file(CM02_DIR / f"{PILOT_PREFIX}_registro.json"),
               "libro_sha256": sha256_file(pilot_book), "n": len(pilot_refs),
               "tasas": json.loads(json.dumps(process_rates(pilot_val, pilot_refs), default=int))},
}
CM02_KEY = hashlib.sha256(json.dumps(cm02_protocol, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
CM02_FREEZE_DIR = PATHS["metrics"] / f"{CM02_FREEZE_PREFIX}{CM02_KEY[:12]}"
others = [d.name for d in PATHS["metrics"].glob(f"{CM02_FREEZE_PREFIX}*") if d != CM02_FREEZE_DIR]
assert not others, f"ya hay otra congelación de CM02 ({others}): cambiarla requiere una decisión del investigador"
cm02_manifest = CM02_FREEZE_DIR / MANIFEST_NAME
if cm02_manifest.exists() and (verify_manifest(cm02_manifest)["estado"] == "ok").all() \
        and read_json(cm02_manifest).get("key") == CM02_KEY:
    print(f"Guía 2.0 ya congelada con esta clave (manifiesto verificado): {CM02_FREEZE_DIR}")
else:
    CM02_FREEZE_DIR.mkdir(parents=True, exist_ok=True)
    write_json_atomic({**cm02_protocol, "key": CM02_KEY}, CM02_FREEZE_DIR / "congelacion.json")
    write_manifest(CM02_FREEZE_DIR, ["congelacion.json"],
                   {"stage": "CM02", "kind": "congelacion_guia", "key": CM02_KEY, "host": SERVER_ID,
                    "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    print(f"Guía 2.0 congelada: {CM02_FREEZE_DIR}")
print(json.dumps({"key": CM02_KEY[:12], "guia_2": cm02_protocol["guia_2_sha256"][:12],
                  "codigo": cm02_protocol["code_fingerprint"][:12], "piloto": cm02_protocol["piloto"]["tasas"]},
                 ensure_ascii=False))
print("4.1k OK: guía 2.0 y código de CM02 congelados; ya se puede muestrear test (4.2a)")
