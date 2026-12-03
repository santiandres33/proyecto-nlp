# 4.1i · CM02 (2/2): Libro 2 de validación, ronda 2, referencias finales, tasas del proceso y control de anclaje (guía 2.0 §6–§9); pruebas
# Las mismas reglas de 4.1e; una sola referencia por oración (borrado, o la versión libre validada si T4 = no).
# --- Libro 2 · investigador, validación sí/no (guía 2.0 §6) ---------------------------------------------------
V_SHEETS = ("0_instrucciones", "V1_marcas", "V2_libre")
V2_COLUMNS = ("orden", "sample_id", "x", "vista_previa", "borrado_vale_t4", "aplica", "ref_libre_propuesta",
              "libre_vale", "notas")
V_MINUTES = {"V1": "B3", "V2": "B4"}
V_FORMULA_TEST = "B6"
V_INSTRUCTIONS = (
    ("Libro 2 · Validación de las propuestas del agente (CM02). Guía: anotaciones/guia_referencias_2.md, §6",),
    (),
    ("Minutos de V1 (hoja V1_marcas)", None),
    ("Minutos de V2 (hoja V2_libre)", None),
    (),
    ("Prueba de fórmulas (debe decir OK; si muestra un error, avisa)", None),
    (),
    ("Cómo trabajar",),
    ("Haz V1_marcas completa y después V2_libre. Todo se responde con si/no de la lista desplegable.",),
    ("Nada viene prellenado: una celda vacía queda pendiente. Ante la duda, no.",),
    ("ok_n: ¿la marca es valoración del autor? Si dices no, la palabra se queda en la oración.",),
    ("falta: ¿falta alguna palabra valorativa fuera de comillas? Si es si, cópiala literal en palabras_añadidas "
     "(separadas por |). Es lo único que escribes.",),
    ("borrado_vale (T4): mira la vista_previa. ¿Es neutral, gramatical y conserva todos los hechos?",),
    ("V2_libre: solo las filas con T4 = no (las demás salen en gris). ¿La versión libre es una sustitución mínima "
     "que conserva los hechos? Si la fila no trae versión libre, no respondas: pasa a la ronda 2.",),
    ("Nunca se edita: texto entre comillas, cifras, negaciones, verbos de habla ni nombres.",),
    ("Guarda como .xlsx (nunca CSV) y súbelo a anotaciones/cm02/ con el mismo nombre.",),
)


def v1_columns(n_marks: int) -> tuple:
    marks = tuple(c for i in range(1, n_marks + 1) for c in (f"marca_{i}", f"ok_{i}"))
    return ("orden", "sample_id", "x") + marks + ("falta", "palabras_añadidas", "marcas_finales", "vista_previa",
                                                  "aplica_t4", "borrado_vale", "notas")


def n_mark_columns(proposals: list[dict]) -> int:
    return max([3] + [len(p["marcas"]) for p in proposals])


def build_validation_book(rows: list[dict], proposals: list[dict], path: Path) -> None:
    """Libro 2 (nunca sobrescribe): X, IDs, marcas y ref_libre del agente bloqueadas; ok_n, falta, T4 y libre_vale
    con lista si/no y sin valor; vista previa con las marcas aceptadas + añadidas. Casillas sin objeto, bloqueadas."""
    assert not path.exists(), f"{path} ya existe: no se sobrescribe"
    assert [p["sample_id"] for p in proposals] == [r["sample_id"] for r in rows]
    assert not any(r["x"].startswith("=") for r in rows)
    k, n = n_mark_columns(proposals), len(rows)
    cols1 = v1_columns(k)
    c1 = {c: get_column_letter(i) for i, c in enumerate(cols1, start=1)}
    c2 = {c: get_column_letter(i) for i, c in enumerate(V2_COLUMNS, start=1)}
    n_props = [len(p["marcas"]) for p in proposals]
    wb = new_book(V_INSTRUCTIONS, V_MINUTES, V_FORMULA_TEST)
    values = []
    for r, (row, prop) in enumerate(zip(rows, proposals), start=2):
        v = {"orden": r - 1, "sample_id": row["sample_id"], "x": row["x"]}
        parts = []
        for i, mark in enumerate(prop["marcas"], start=1):
            v[f"marca_{i}"] = mark
            parts.append(f'IF({c1[f"ok_{i}"]}{r}="si",{c1[f"marca_{i}"]}{r},"")')
        parts.append(f'{c1["palabras_añadidas"]}{r}')
        v["marcas_finales"] = f'=_xlfn.TEXTJOIN(" {MARK_SEPARATOR} ",TRUE,{",".join(parts)})'
        v["vista_previa"] = preview_formula(f'{c1["x"]}{r}', f'{c1["marcas_finales"]}{r}')
        v["aplica_t4"] = f'=IF({c1["marcas_finales"]}{r}<>"","si","no aplica")'
        values.append(v)
    ws1 = wb.create_sheet(V_SHEETS[1])
    fill_sheet(ws1, cols1, values,
               lambda c, i: c in ("falta", "palabras_añadidas", "borrado_vale", "notas")
               or (c.startswith("ok_") and int(c[3:]) <= n_props[i]),
               tuple(f"ok_{i}" for i in range(1, k + 1)) + ("falta", "borrado_vale"), arrays=("vista_previa",))
    for i in range(1, k + 1):  # casillas ok sin marca: gris
        for r in range(2, n + 2):
            if i > n_props[r - 2]:
                ws1[f'{c1[f"ok_{i}"]}{r}'].fill = CM02_FILLS["gray"]
    t4 = c1["borrado_vale"]
    ws1.conditional_formatting.add(f"{t4}2:{t4}{n + 1}", FormulaRule(formula=[f'${c1["aplica_t4"]}2<>"si"'],
                                                                      fill=CM02_FILLS["gray"]))
    s1 = f"'{V_SHEETS[1]}'"
    values = [{"orden": r - 1, "sample_id": row["sample_id"], "x": row["x"],
               "vista_previa": f'={s1}!{c1["vista_previa"]}{r}&""', "borrado_vale_t4": f'={s1}!{t4}{r}&""',
               "aplica": f'=IF({c2["borrado_vale_t4"]}{r}="no","si","no aplica")',
               "ref_libre_propuesta": prop["ref_libre"] or None}
              for r, (row, prop) in enumerate(zip(rows, proposals), start=2)]
    ws2 = wb.create_sheet(V_SHEETS[2])
    fill_sheet(ws2, V2_COLUMNS, values,
               lambda c, i: c == "notas" or (c == "libre_vale" and bool(proposals[i]["ref_libre"])), ("libre_vale",))
    gray_rows(ws2, V2_COLUMNS, n, f'${c2["aplica"]}2<>"si"')
    save_book(wb, path)


def word_keys(text: str) -> list[str]:
    return [unit_key(u) for u, _, _ in units(text) if is_word(u)]


def load_validation_book(path: Path, rows: list[dict], proposals: list[dict]):
    """Lee el Libro 2: comprueba filas, IDs, X, marcas y ref_libre del agente byte a byte; deriva por oración las
    marcas finales (con su origen), el caso, la referencia y el estado (OK, AVISO, ERROR, PENDIENTE, RONDA_2)."""
    wb = load_workbook(path, data_only=True)
    assert all(s in wb.sheetnames for s in V_SHEETS), wb.sheetnames
    v1 = read_sheet(wb, V_SHEETS[1], v1_columns(n_mark_columns(proposals)), rows)
    v2 = read_sheet(wb, V_SHEETS[2], V2_COLUMNS, rows)
    minutes = {key: cell_text(wb[V_SHEETS[0]][ref].value) for key, ref in V_MINUTES.items()}
    minutes["prueba_formulas"] = cell_text(wb[V_SHEETS[0]][V_FORMULA_TEST].value)
    out, problems = [], []
    for i, (row, prop) in enumerate(zip(rows, proposals)):
        x, msgs, pending, free = row["x"], [], [], prop["ref_libre"]
        assert [v1[f"marca_{j}"].iat[i] for j in range(1, len(prop["marcas"]) + 1)] == prop["marcas"], "marca cambiada"
        assert v2["ref_libre_propuesta"].iat[i] == free, "ref_libre del agente cambiada"
        decisions = []
        for j, mark in enumerate(prop["marcas"], start=1):
            value = label(v1[f"ok_{j}"].iat[i])
            if value and value not in YES_NO:
                msgs.append(("ERROR", f"ok_{j}: valor «{value}» no válido"))
            elif not value:
                pending.append(f"ok_{j}")
            decisions.append({"marca": mark, "origen": "agente", "ok": value})
        falta, added = label(v1["falta"].iat[i]), marks_of(v1["palabras_añadidas"].iat[i])
        t4, libre_ok = label(v1["borrado_vale"].iat[i]), label(v2["libre_vale"].iat[i])
        for name, value in (("falta", falta), ("borrado_vale", t4), ("libre_vale", libre_ok)):
            if value and value not in YES_NO:
                msgs.append(("ERROR", f"{name}: valor «{value}» no válido"))
        if not falta:
            pending.append("falta")
        elif falta == "si" and not added:
            pending.append("palabras_añadidas")
        elif falta == "no" and added:
            msgs.append(("AVISO", "falta = no pero hay palabras añadidas: se usan"))
        final = [d["marca"] for d in decisions if d["ok"] == "si"] + added
        decisions += [{"marca": m, "origen": "investigador", "ok": "si"} for m in added]
        result = {"caso": "", "referencia": None, "ref_borrado": None}
        to_round2 = bool(final) and t4 == "no" and (libre_ok == "no" or not free)
        if final:
            msgs += overlap_messages(x, final)  # causa clara si una marca añadida comparte palabras o comas con otra
            if not t4:
                pending.append("borrado_vale")
            elif t4 == "no" and free and not libre_ok:
                pending.append("libre_vale")
            if t4 == "no" and not free:
                msgs.append(("AVISO", "T4 = no y el agente no propuso ref_libre: la escribe en la ronda 2"))
            if t4 == "no" and not free and libre_ok:
                msgs.append(("AVISO", "no había ref_libre propuesta: libre_vale se ignora"))
            checked = check_annotation(x, {
                "hay_hechos": "si", "hay_valoracion_autor": "si",
                "palabras_valorativas": f" {MARK_SEPARATOR} ".join(final), "borrado_vale": t4 or "si",
                "igual_a_vista_previa": "si" if t4 != "no" else "", "ref_libre": (free if t4 == "no" else "") or x,
                "vista_previa_excel": v1["vista_previa"].iat[i]})
            msgs += [(p["nivel"], f'{p["tarea"]}: {p["mensaje"]}') for p in checked["problemas"]
                     if p["nivel"] in ("ERROR", "AVISO") and not (to_round2 and p["tarea"] == "T5")]
            if t4 == "no" and free and libre_ok != "no":
                free_words, x_words = word_keys(free), word_keys(x)
                windows = lambda hay, needle: sum(hay[k:k + len(needle)] == needle for k in range(len(hay)))
                for m in final:  # la ref_libre se escribió para las marcas del agente: ¿quita también las añadidas?
                    if word_keys(m) and windows(free_words, word_keys(m)) >= windows(x_words, word_keys(m)):
                        msgs.append(("AVISO", f"ref_libre conserva «{m}», que está en las marcas finales: "
                                              "¿libre_vale = no?"))
                for d in decisions:
                    if d["origen"] == "agente" and d["ok"] == "no" and \
                            not token_window(free_words, word_keys(d["marca"])):
                        msgs.append(("AVISO", f"ref_libre quita «{d['marca']}», que rechazaste: ¿libre_vale = no?"))
            result["ref_borrado"] = checked["ref_borrado"]
            if t4 == "si":
                result.update(caso="borrado_suficiente", referencia=checked["ref_borrado"])
            elif t4 == "no" and libre_ok == "si" and free:
                result.update(caso="requiere_sustitucion", referencia=" ".join(free.split()))
        elif not pending:
            result.update(caso="sin_intervencion", referencia=x)
        if t4 and not final:
            msgs.append(("AVISO", "borrado_vale respondido sin marcas finales: se ignora"))
        state = state_of(msgs, pending, to_round2)
        if state not in ("OK", "AVISO"):  # sin referencia hasta que se corrija o se complete
            result.update(caso="", referencia=None)
        problems += [{"orden": i + 1, "nivel": lvl, "mensaje": m} for lvl, m in msgs]
        problems += [{"orden": i + 1, "nivel": "PENDIENTE", "mensaje": p} for p in pending]
        out.append({"orden": i + 1, "sample_id": row["sample_id"], "estado": state, **result,
                    "marcas_finales": final, "sin_marcas_validas": not final and not pending, "decisiones": decisions,
                    "t4": t4, "libre_vale": libre_ok, "ref_libre_propuesta": free, "notas": " / ".join(
                        s for s in (v1["notas"].iat[i], v2["notas"].iat[i]) if s)})
    return pd.DataFrame(out), pd.DataFrame(problems, columns=["orden", "nivel", "mensaje"]), minutes


# --- Ronda 2: el agente reescribe la ref_libre con la nota; si se rechaza otra vez, la escribe el investigador ------
R2_COLUMNS = ("orden", "sample_id", "x", "marcas_finales", "vista_previa", "nota_ronda_1", "ref_libre_ronda_2",
              "libre_vale", "ref_libre_investigador", "notas")
R2_MINUTES = {"R2": "B3"}
R2_FORMULA_TEST = "B5"
R2_INSTRUCTIONS = (
    ("Ronda 2 · Versión libre reescrita por el agente (CM02). Guía: anotaciones/guia_referencias_2.md, §6",),
    (),
    ("Minutos (hoja R2_libre)", None),
    (),
    ("Prueba de fórmulas (debe decir OK; si muestra un error, avisa)", None),
    (),
    ("Cómo trabajar",),
    ("libre_vale: ¿la ref_libre_ronda_2 es una sustitución mínima que conserva los hechos? Ante la duda, no.",),
    ("Si es no, escribe tú la versión en ref_libre_investigador, editando sobre la copia de X. Si es si, no la "
     "toques.",),
    ("Nunca se edita: texto entre comillas, cifras, negaciones, verbos de habla ni nombres.",),
    ("Guarda como .xlsx (nunca CSV) y súbelo a anotaciones/cm02/ con el mismo nombre.",),
)


def round2_items(validation: pd.DataFrame, rows: list[dict]) -> list[dict]:
    """Entrada de la ronda 2: filas RONDA_2 del Libro 2 con sus marcas finales, la ref_libre rechazada y la nota."""
    xs = {r["sample_id"]: r["x"] for r in rows}
    return [{"sample_id": v.sample_id, "x": xs[v.sample_id], "marcas_finales": v.marcas_finales,
             "vista_previa": v.ref_borrado, "ref_libre_rechazada": v.ref_libre_propuesta, "nota": v.notas}
            for v in validation.itertuples() if v.estado == "RONDA_2"]


def build_round2_book(items: list[dict], proposals: list[dict], path: Path) -> None:
    """Libro de la ronda 2 (nunca sobrescribe): todo bloqueado salvo libre_vale, ref_libre_investigador (copia de X)
    y notas."""
    assert not path.exists(), f"{path} ya existe: no se sobrescribe"
    assert [p["sample_id"] for p in proposals] == [r["sample_id"] for r in items]
    wb = new_book(R2_INSTRUCTIONS, R2_MINUTES, R2_FORMULA_TEST)
    values = [{"orden": i, "sample_id": it["sample_id"], "x": it["x"],
               "marcas_finales": f" {MARK_SEPARATOR} ".join(it["marcas_finales"]), "vista_previa": it["vista_previa"],
               "nota_ronda_1": it["nota"] or None, "ref_libre_ronda_2": p["ref_libre"],
               "ref_libre_investigador": it["x"]}
              for i, (it, p) in enumerate(zip(items, proposals), start=1)]
    fill_sheet(wb.create_sheet("R2_libre"), R2_COLUMNS, values,
               lambda c, i: c in ("libre_vale", "ref_libre_investigador", "notas"), ("libre_vale",))
    save_book(wb, path)


def load_round2_book(path: Path, items: list[dict], proposals: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Lee la ronda 2: referencia = ref_libre del agente si libre_vale = si, o la del investigador si es no."""
    wb = load_workbook(path, data_only=True)
    sheet = read_sheet(wb, "R2_libre", R2_COLUMNS, items)
    out, problems = [], []
    for i, (it, p) in enumerate(zip(items, proposals)):
        x, msgs, pending = it["x"], [], []
        assert sheet["ref_libre_ronda_2"].iat[i] == p["ref_libre"], "ref_libre del agente cambiada"
        ok, own = label(sheet["libre_vale"].iat[i]), " ".join(sheet["ref_libre_investigador"].iat[i].split())
        own_changed = own != " ".join(x.split())
        if ok and ok not in YES_NO:
            msgs.append(("ERROR", f"libre_vale: valor «{ok}» no válido"))
        elif not ok:
            pending.append("libre_vale")
        elif ok == "no" and not own_changed:
            pending.append("ref_libre_investigador")
        elif ok == "si" and own_changed:
            msgs.append(("AVISO", "libre_vale = si: ref_libre_investigador se ignora"))
        free, origin = (p["ref_libre"], "agente_r2") if ok == "si" else (own, "investigador")
        if ok in YES_NO and not pending:
            found, _ = check_marks_and_free(x, it["marcas_finales"], free)
            msgs += found
        state = state_of(msgs, pending)
        problems += [{"orden": i + 1, "nivel": lvl, "mensaje": m} for lvl, m in msgs]
        problems += [{"orden": i + 1, "nivel": "PENDIENTE", "mensaje": m} for m in pending]
        out.append({"orden": i + 1, "sample_id": it["sample_id"], "estado": state, "libre_vale_r2": ok,
                    "origen_libre": origin if state in ("OK", "AVISO") else "",
                    "referencia": " ".join(free.split()) if state in ("OK", "AVISO") else None})
    return pd.DataFrame(out), pd.DataFrame(problems, columns=["orden", "nivel", "mensaje"])


# --- Referencias finales, tasas del proceso y control de anclaje (guía 2.0 §7 y §9) --------------------------------
def assemble_references(blind: pd.DataFrame, validation: pd.DataFrame = None,
                        round2: pd.DataFrame = None) -> pd.DataFrame:
    """Una referencia por oración del Libro 1. Solo es congelable si todas quedan en OK o AVISO."""
    val = {} if validation is None else {v["sample_id"]: v for v in validation.to_dict("records")}
    r2 = {} if round2 is None else {v["sample_id"]: v for v in round2.to_dict("records")}
    out = []
    for b in blind.to_dict("records"):
        rec = {"sample_id": b["sample_id"], "x": b["x"], "reference_type": REFERENCE_TYPE, "control": b["control"],
               "marcas_finales": [], "origen_marcas": [], "origen_referencia": "", "caso": "", "referencia": None,
               "sin_marcas_validas": False, "estado": b["estado"]}
        if b["estado"] not in ("OK", "AVISO"):
            pass
        elif b["destino"] == "sin_intervencion":
            rec.update(caso="sin_intervencion", referencia=b["x"], origen_referencia="x")
        elif b["destino"] == "vacio":
            rec.update(caso="vacio", referencia="", origen_referencia="vacio")
        elif b["sample_id"] not in val:
            rec["estado"] = "PENDIENTE"
        else:
            v = val[b["sample_id"]]
            rec.update(estado=v["estado"], marcas_finales=v["marcas_finales"],
                       origen_marcas=[d["origen"] for d in v["decisiones"] if d["ok"] == "si"],
                       sin_marcas_validas=v["sin_marcas_validas"])
            if v["estado"] in ("OK", "AVISO"):
                rec.update(caso=v["caso"], referencia=v["referencia"], origen_referencia=(
                    "x" if v["caso"] == "sin_intervencion" else "borrado" if v["caso"] == "borrado_suficiente"
                    else "agente_r1"))
            elif v["estado"] == "RONDA_2" and b["sample_id"] in r2:
                w = r2[b["sample_id"]]
                rec["estado"] = w["estado"]
                if w["estado"] in ("OK", "AVISO"):
                    rec.update(caso="requiere_sustitucion", referencia=w["referencia"],
                               origen_referencia=w["origen_libre"])
        out.append(rec)
    return pd.DataFrame(out)


def marked_units(x: str, marks: list[str]) -> set[int]:
    return {i for item in delete_marked(x, marks)[1] for i in (item["posiciones"] or [])}


def control_metrics(blind: pd.DataFrame, references: pd.DataFrame, proposals: list[dict]) -> dict:
    """Control de anclaje (guía 2.0 §9): F1 micro de unidades marcadas (control frente a final y frente a la
    propuesta; el control hace de referencia) y % de unidades de X borradas (control frente a final)."""
    props = {p["sample_id"]: p["marcas"] for p in proposals}
    final = {r["sample_id"]: r for r in references.to_dict("records")}
    counts = {"final": [0, 0, 0], "propuesta": [0, 0, 0]}
    n_units = deleted_control = deleted_final = 0
    rows = []
    for b in blind[blind["control"]].to_dict("records"):
        f = final[b["sample_id"]]
        if f["estado"] not in ("OK", "AVISO"):
            continue
        x = b["x"]
        gold = marked_units(x, b["marcas_control"])
        sets = {"final": marked_units(x, f["marcas_finales"]), "propuesta": marked_units(x, props[b["sample_id"]])}
        for k, pred in sets.items():
            tp, fp, fn = counts[k]
            counts[k] = [tp + len(gold & pred), fp + len(pred - gold), fn + len(gold - pred)]
        n_units += len(units(x))
        deleted_control += len(gold)
        deleted_final += len(sets["final"])
        rows.append({"sample_id": b["sample_id"], "control": len(gold), "final": len(sets["final"]),
                     "propuesta": len(sets["propuesta"]), "unidades": len(units(x))})
    f1 = lambda tp, fp, fn: round(2 * tp / (2 * tp + fp + fn), 3) if 2 * tp + fp + fn else None
    return {"filas_control": len(rows), "f1_control_final": f1(*counts["final"]),
            "f1_control_propuesta": f1(*counts["propuesta"]),
            "pct_borrado_control": round(100 * deleted_control / n_units, 1) if n_units else None,
            "pct_borrado_final": round(100 * deleted_final / n_units, 1) if n_units else None, "detalle": rows}


def process_rates(validation: pd.DataFrame, references: pd.DataFrame) -> dict:
    """Tasas del proceso (guía 2.0 §9)."""
    d = [x for ds in validation["decisiones"] for x in ds]
    agent = [x for x in d if x["origen"] == "agente"]
    origin = references["origen_referencia"].value_counts().to_dict()
    return {"marcas_propuestas": len(agent), "aceptadas": sum(x["ok"] == "si" for x in agent),
            "rechazadas": sum(x["ok"] == "no" for x in agent),
            "añadidas": sum(x["origen"] == "investigador" for x in d),
            "t4_si": int((validation["t4"] == "si").sum()), "t4_no": int((validation["t4"] == "no").sum()),
            "libre_r1": origin.get("agente_r1", 0), "libre_r2": origin.get("agente_r2", 0),
            "libre_investigador": origin.get("investigador", 0),
            "sin_marcas_validas": int(references["sin_marcas_validas"].sum()),
            "casos": references.loc[references["caso"] != "", "caso"].value_counts().to_dict()}


def agent_metrics(blind: pd.DataFrame, references: pd.DataFrame, proposals: list[dict]) -> dict:
    """Test (guía 2.0 §9): coincidencia en T2 entre el agente (propone alguna marca) y el investigador, sobre las
    oraciones con T1 = si; y candidatas ofrecidas y elegidas en las filas que validó el investigador."""
    props = {p["sample_id"]: p for p in proposals}
    final = {r["sample_id"]: r for r in references.to_dict("records")}
    t2 = {"ambos_si": 0, "ambos_no": 0, "solo_agente": 0, "solo_investigador": 0}
    offered = chosen = 0
    for b in blind.to_dict("records"):
        p = props[b["sample_id"]]
        if b["t1"] == "si" and b["t2"] in YES_NO:
            agent, human = bool(p["marcas"]), b["t2"] == "si"
            t2["ambos_si" if agent and human else "ambos_no" if not (agent or human)
               else "solo_agente" if agent else "solo_investigador"] += 1
        if b["destino"] == "agente":
            offered += len(p.get("candidatas", []))
            chosen += sum(c in final[b["sample_id"]]["marcas_finales"] for c in p.get("candidatas", []))
    n = sum(t2.values())
    return {"t2": t2, "t2_coincidencia_pct": round(100 * (t2["ambos_si"] + t2["ambos_no"]) / n, 1) if n else None,
            "candidatas_ofrecidas": offered, "candidatas_elegidas": chosen}


# --- Pruebas con oraciones inventadas (MASTER_PLAN §1.2; ninguna procede de un corpus) ------------------------------
VAL_CASES = [  # (x, propuesta, respuestas, estado, caso, referencia o fragmento de mensaje)
    ("El incompetente ministro firmó el decreto.", (["incompetente"], "El ministro firmó el decreto."),
     {"ok_1": "si", "falta": "no", "borrado_vale": "si"}, "OK", "borrado_suficiente", "El ministro firmó el decreto."),
    ("El alcalde despilfarró 500 millones.", (["despilfarró"], "El alcalde gastó 500 millones."),
     {"ok_1": "si", "falta": "no", "borrado_vale": "no", "libre_vale": "si"}, "OK", "requiere_sustitucion",
     "El alcalde gastó 500 millones."),
    ("El ambicioso plan del gobierno, por desgracia, llegó tarde.",
     (["ambicioso", ", por desgracia,"], "El plan del gobierno llegó tarde."),
     {"ok_1": "no", "ok_2": "si", "falta": "no", "borrado_vale": "si"}, "OK", "borrado_suficiente",
     "El ambicioso plan del gobierno llegó tarde."),
    ("El gobierno, increíblemente, aprobó la polémica reforma.",
     ([", increíblemente,"], "El gobierno aprobó la reforma."),
     {"ok_1": "si", "falta": "si", "palabras_añadidas": "polémica", "borrado_vale": "si"}, "OK", "borrado_suficiente",
     "El gobierno aprobó la reforma."),
    ('La diputada calificó el plan de "un desastre absoluto".', ([], ""), {"falta": "no"}, "OK", "sin_intervencion",
     'La diputada calificó el plan de "un desastre absoluto".'),
    ("El polémico ministro renunció.", (["polémico"], "El ministro renunció."), {"falta": "no"},
     "PENDIENTE", "", "ok_1"),
    ("El alcalde despilfarró los fondos.", (["despilfarró"], "El alcalde gastó los fondos públicos."),
     {"ok_1": "si", "falta": "no", "borrado_vale": "no", "libre_vale": "no", "notas": "añade «públicos»"},
     "RONDA_2", "", ""),
    ('El ministro, por suerte, calificó la ley de "un éxito rotundo".',
     ([", por suerte,"], 'El ministro calificó la ley de "un éxito rotundo".'),
     {"ok_1": "si", "falta": "si", "palabras_añadidas": "rotundo", "borrado_vale": "si"},
     "ERROR", "", "entre comillas"),
    ("El cruel dictador cayó.", (["cruel"], "El dictador cayó."), {"ok_1": "si", "falta": "si", "borrado_vale": "si"},
     "PENDIENTE", "", "palabras_añadidas"),
    ("El alcalde despilfarró 500 millones en 2023.", (["despilfarró"], "El alcalde gastó millones en 2023."),
     {"ok_1": "si", "falta": "no", "borrado_vale": "no", "libre_vale": "si"}, "ERROR", "", "cifra"),
    ("El concejal derrochó el presupuesto.", ([], ""),
     {"falta": "si", "palabras_añadidas": "derrochó", "borrado_vale": "no"}, "RONDA_2", "", "ronda 2"),
    ("El ambicioso ministro, lamentablemente, renunció.",
     (["ambicioso", ", lamentablemente,"], "El ministro renunció."),
     {"ok_1": "no", "ok_2": "si", "falta": "no", "borrado_vale": "no", "libre_vale": "si"}, "AVISO",
     "requiere_sustitucion", "El ministro renunció."),
    ("El alcalde, por desgracia, despilfarró los fondos.", ([", por desgracia,"], "El alcalde despilfarró los fondos."),
     {"ok_1": "si", "falta": "si", "palabras_añadidas": "despilfarró", "borrado_vale": "no", "libre_vale": "si"},
     "AVISO", "requiere_sustitucion", "El alcalde despilfarró los fondos."),
]
R2_CASES = {  # fila de VAL_CASES → (ref_libre de la ronda 2, respuestas, estado, origen)
    6: ("El alcalde gastó los fondos.", {"libre_vale": "si"}, "OK", "agente_r2"),
    10: ("El concejal derrochó el presupuesto.",
         {"libre_vale": "no", "ref_libre_investigador": "El concejal gastó el presupuesto."}, "OK", "investigador"),
}


def write_reply(path: Path, data: list) -> str:
    """Guarda una respuesta simulada del agente y devuelve su hash (lo que se anota en el registro)."""
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return sha256_file(path)


with tempfile.TemporaryDirectory() as tmp_dir:
    tmp = Path(tmp_dir)
    # Propuestas: lote con hash; la propuesta con ERROR (fila 10) se para antes del libro
    t_rows = [{"sample_id": f"v#{i}", "x": x} for i, (x, *_) in enumerate(VAL_CASES)]
    t_props = [{"sample_id": r["sample_id"], "marcas": p[0], "ref_libre": p[1]}
               for r, (_, p, *_) in zip(t_rows, VAL_CASES)]
    t_states = [check_proposal(r["x"], p)["estado"] for r, p in zip(t_rows, t_props)]
    assert t_states[9] == "ERROR" and all(s in ("OK", "AVISO") for i, s in enumerate(t_states) if i != 9), t_states
    assert parse_agent_reply("```json\n" + json.dumps(t_props, ensure_ascii=False) + "\n```", t_rows) == t_props
    t_record = {"sha256": {}}
    assert agent_batch("prueba", t_rows, t_record, folder=tmp)[0] is None and (tmp / "prueba_prompt.md").exists()
    t_record["sha256"] = {"prompt": sha256_file(tmp / "prueba_prompt.md"),
                          "propuestas_ronda1": write_reply(tmp / "prueba_propuestas_ronda1.json", t_props)}
    try:
        agent_batch("prueba", t_rows, t_record, folder=tmp)
        raise RuntimeError("debía fallar")
    except AssertionError as error:
        assert "ERROR" in str(error), error
    t_record["sha256"]["propuestas_ronda1"] = "otro"
    try:
        agent_batch("prueba", t_rows, t_record, folder=tmp)
        raise RuntimeError("debía fallar")
    except AssertionError as error:
        assert "hash distinto" in str(error), error
    t_kept, t_kept_props = t_rows[:9] + t_rows[10:], t_props[:9] + t_props[10:]
    assert agent_batch("prueba2", t_kept, t_record, folder=tmp)[0] is None  # escribe su prompt
    t_record["sha256"].update(prompt=sha256_file(tmp / "prueba2_prompt.md"),
                              propuestas_ronda1=write_reply(tmp / "prueba2_propuestas_ronda1.json", t_kept_props))
    assert agent_batch("prueba2", t_kept, t_record, folder=tmp)[0] == t_kept_props

    # Libro 2 (con las 12 filas, para probar también que el lector para la fila 10)
    build_validation_book(t_rows, t_props, tmp / "libro2.xlsx")
    wb = load_workbook(tmp / "libro2.xlsx")
    ws1, ws2 = wb["V1_marcas"], wb["V2_libre"]
    assert ws1["C2"].protection.locked and ws1["D2"].protection.locked  # x y marca_1
    assert not ws1["E2"].protection.locked and ws1["E6"].protection.locked  # ok_1 con marca / sin marca (fila 5)
    assert not ws2["H2"].protection.locked and ws2["H6"].protection.locked  # libre_vale con / sin propuesta
    answer_book(tmp / "libro2.xlsx", {
        "V1_marcas": {i: {k: v for k, v in c[2].items() if k != "libre_vale"} for i, c in enumerate(VAL_CASES)},
        "V2_libre": {i: {k: v for k, v in c[2].items() if k == "libre_vale"} for i, c in enumerate(VAL_CASES)}})
    t_validation, t_v_problems, _ = load_validation_book(tmp / "libro2.xlsx", t_rows, t_props)
    for i, (x, _, _, state, case, expected) in enumerate(VAL_CASES):
        row, msgs = t_validation.iloc[i], " | ".join(t_v_problems.loc[t_v_problems["orden"] == i + 1, "mensaje"])
        assert row["estado"] == state and row["caso"] == case, (x, row["estado"], row["caso"], msgs)
        assert row["referencia"] == expected if state in ("OK", "AVISO") else expected in msgs, (x, msgs)
    assert "que rechazaste" in " ".join(t_v_problems.loc[t_v_problems["orden"] == 12, "mensaje"])
    assert "conserva «despilfarró»" in " ".join(t_v_problems.loc[t_v_problems["orden"] == 13, "mensaje"])

    # Ronda 2: el agente reescribe con la nota; la segunda vez que se rechaza, la escribe el investigador
    t_items = round2_items(t_validation, t_rows)
    assert [it["sample_id"] for it in t_items] == [f"v#{i}" for i in R2_CASES]
    assert t_items[0]["nota"] == "añade «públicos»" and t_items[1]["ref_libre_rechazada"] == ""
    agent_batch("prueba", t_items, t_record, round2=True, folder=tmp)
    t_record["sha256"].update(prompt_ronda2=sha256_file(tmp / "prueba_prompt_ronda2.md"), propuestas_ronda2=write_reply(
        tmp / "prueba_propuestas_ronda2.json", [{"sample_id": it["sample_id"], "ref_libre": R2_CASES[int(
            it["sample_id"][2:])][0]} for it in t_items]))
    t_props2, _ = agent_batch("prueba", t_items, t_record, round2=True, folder=tmp)
    build_round2_book(t_items, t_props2, tmp / "ronda2.xlsx")
    answer_book(tmp / "ronda2.xlsx", {"R2_libre": {i: R2_CASES[int(it["sample_id"][2:])][1]
                                                   for i, it in enumerate(t_items)}})
    t_r2, t_r2_problems = load_round2_book(tmp / "ronda2.xlsx", t_items, t_props2)
    assert list(t_r2["estado"]) == ["OK", "OK"] and list(t_r2["origen_libre"]) == ["agente_r2", "investigador"], t_r2

    # Referencias, tasas y control: un Libro 1 de 4 oraciones con X de VAL_CASES (filas 1, 4, 5 y 7)
    t_mini = [t_rows[0], t_rows[3], t_rows[4], t_rows[6]]
    t_mini_blind = pd.DataFrame([{"sample_id": r["sample_id"], "x": r["x"], "destino": "agente", "estado": "OK",
                                  "control": c, "marcas_control": m} for r, c, m in zip(
        t_mini, [True, False, True, False], [["incompetente", "ministro"], [], [], []])])
    t_val_mini = t_validation[t_validation["sample_id"].isin([r["sample_id"] for r in t_mini])]
    t_refs = assemble_references(t_mini_blind, t_val_mini, t_r2)
    assert list(t_refs["referencia"]) == ["El ministro firmó el decreto.", "El gobierno aprobó la reforma.",
                                          VAL_CASES[4][0], "El alcalde gastó los fondos."], list(t_refs["referencia"])
    assert list(t_refs["origen_referencia"]) == ["borrado", "borrado", "x", "agente_r2"]
    assert t_refs.loc[1, "origen_marcas"] == ["agente", "investigador"] and t_refs.loc[2, "sin_marcas_validas"]
    t_ctrl = control_metrics(t_mini_blind, t_refs, t_props)
    # fila 1: control {incompetente, ministro}; final y propuesta {incompetente} → F1 = 2/3; fila 5: todo vacío
    assert (t_ctrl["filas_control"], t_ctrl["f1_control_final"], t_ctrl["f1_control_propuesta"]) == (2, 0.667, 0.667)
    t_rates = process_rates(t_val_mini, t_refs)
    assert [t_rates[k] for k in ("marcas_propuestas", "aceptadas", "añadidas", "libre_r2")] == [3, 3, 1, 1], t_rates
    assert t_rates["sin_marcas_validas"] == 1 and t_rates["casos"]["borrado_suficiente"] == 2, t_rates

    # Test (blind): candidatas, formato y métricas del agente
    t_x = "El gobierno, increíblemente, aprobó la polémica reforma."
    t_ok = {"sample_id": "c#0", "marcas": [", increíblemente,"], "candidatas": ["polémica"],
            "ref_libre": "El gobierno aprobó la polémica reforma."}
    assert check_proposal(t_x, t_ok)["estado"] == "OK", check_proposal(t_x, t_ok)
    for cands, fragment in ((["increíblemente"], "no es una copia literal"), (["reforma", "polémica"], "en orden"),
                            (["El", "gobierno", "aprobó", "la", "polémica", "reforma"], "más de 6")):
        t_bad = check_proposal(t_x, {**t_ok, "candidatas": cands})
        assert t_bad["estado"] == "ERROR" and fragment in " ".join(m for _, m in t_bad["mensajes"]), (cands, t_bad)
    t_quote = check_proposal('La diputada calificó el plan de "un desastre".', {
        "marcas": [], "candidatas": ["desastre"], "ref_libre": ""})
    assert t_quote["estado"] == "ERROR" and "candidata" in t_quote["mensajes"][0][1], t_quote
    assert check_proposal("El polémico ministro renunció.", {"marcas": [], "candidatas": ["polémico"],
                                                             "ref_libre": ""})["estado"] == "OK"
    t_c_rows = [{"sample_id": "c#0", "x": t_x}]
    assert parse_agent_reply(json.dumps([t_ok], ensure_ascii=False), t_c_rows, blind=True) == [t_ok]
    for reply, flag in (([t_ok], False), ([{k: v for k, v in t_ok.items() if k != "candidatas"}], True)):
        try:
            parse_agent_reply(json.dumps(reply, ensure_ascii=False), t_c_rows, blind=flag)
            raise RuntimeError("debía fallar")
        except AssertionError:
            pass
    assert "Nadie te" not in build_agent_prompt(t_c_rows) and '"candidatas"' in build_agent_prompt(t_c_rows, blind=True)
    assert "T2 = si" in build_agent_prompt(t_c_rows) and "No sabes qué decidió" in build_agent_prompt(t_c_rows,
                                                                                                     blind=True)
    t_record_b = {"sha256": {}}
    assert agent_batch("ciega", t_c_rows, t_record_b, folder=tmp, blind=True)[0] is None
    t_record_b["sha256"] = {"prompt": sha256_file(tmp / "ciega_prompt.md"),
                            "propuestas_ronda1": write_reply(tmp / "ciega_propuestas_ronda1.json", [t_ok])}
    assert agent_batch("ciega", t_c_rows, t_record_b, folder=tmp, blind=True)[0] == [t_ok]
    (tmp / "ciega_prompt.md").write_text("prompt antiguo", encoding="utf-8")  # lote cerrado con otra guía
    t_record_b["sha256"]["prompt"] = sha256_file(tmp / "ciega_prompt.md")
    assert "no coincide" in agent_batch("ciega", t_c_rows, t_record_b, folder=tmp, blind=True)[1]
    assert "no coincide" not in agent_batch("ciega", t_c_rows, t_record_b, folder=tmp, blind=True,
                                            regenerate=False)[1]
    # métricas del agente: filas 1 y 4 del mini Libro 1 con propuestas a ciegas; más una con T2 = no
    t_m_blind = pd.concat([t_mini_blind.assign(t1="si", t2="si"), pd.DataFrame([{
        "sample_id": "c#9", "x": "El ministerio publicó el informe.", "destino": "sin_intervencion", "estado": "OK",
        "control": False, "marcas_control": [], "t1": "si", "t2": "no"}])], ignore_index=True)
    t_m_props = [{**p, "candidatas": []} for p in t_props if p["sample_id"] in set(t_mini_blind["sample_id"])]
    t_m_props[1]["candidatas"] = ["polémica"]  # fila 4: la eligió el investigador (palabras_añadidas)
    t_m_props.append({"sample_id": "c#9", "marcas": ["informe"], "candidatas": [], "ref_libre": "x"})
    t_m_refs = pd.concat([t_refs, pd.DataFrame([{"sample_id": "c#9", "marcas_finales": []}])], ignore_index=True)
    t_am = agent_metrics(t_m_blind, t_m_refs, t_m_props)
    # T2: filas 1, 4 y 7 con marcas del agente y T2 = si; fila 5 sin marcas (ambos_si no) → solo_investigador; c#9
    assert t_am["t2"] == {"ambos_si": 3, "ambos_no": 0, "solo_agente": 1, "solo_investigador": 1}, t_am
    assert (t_am["candidatas_ofrecidas"], t_am["candidatas_elegidas"]) == (1, 1), t_am
CM02_CODE = [CM02_AGENT_MODEL, REFERENCE_TYPE, CONTROL_MAX, MAX_MARKS_AND_CANDIDATES, AGENT_SECTIONS,
             CM02_PROMPT_HEADER, CM02_PROMPT_FORMAT, CM02_BLIND_HEADER, CM02_BLIND_FORMAT, CM02_ROUND2_HEADER,
             CM02_ROUND2_FORMAT, guide_extract, build_agent_prompt, parse_agent_reply, marks_of, overlap_messages,
             check_marks_and_free, candidate_messages, check_proposal, agent_batch, CM02_FORMULA_TEST, new_book,
             fill_sheet, gray_rows, save_book, preview_formula, read_sheet, state_of, B1_COLUMNS, star_rows,
             control_flags, build_blind_book,
             load_blind_book, V_SHEETS, V2_COLUMNS, v1_columns, n_mark_columns, build_validation_book, word_keys,
             load_validation_book, R2_COLUMNS, round2_items, build_round2_book, load_round2_book, assemble_references,
             marked_units, control_metrics, process_rates, agent_metrics]
print(t_validation[["orden", "estado", "caso", "referencia"]].to_string(index=False))
print(f"4.1i OK: Libro 2 ({len(VAL_CASES)} casos), ronda 2 ({len(R2_CASES)}), referencias y control con oraciones "
      f"inventadas; huella del código de CM02 {code_fingerprint(CM02_CODE)[:12]}")