# 4.1h · CM02 (1/2): agente (prompt, propuestas y lotes con hash) y Libro 1 a ciegas con control (guía 2.0 §2, §4–§5); pruebas
# Reutiliza 4.1e sin cambiarla (la congelación de E03 no se toca). El agente es un subagente de Claude con contexto
# nuevo (nunca el Qwen de B/C) que solo lee el archivo de su prompt; sus respuestas se guardan con hash antes de validar.
CM02_DIR = PATHS["annotations"] / "cm02"
GUIDE2_PATH = PATHS["annotations"] / "guia_referencias_2.md"
CM02_AGENT_MODEL = "claude-opus-5-5"
REFERENCE_TYPE = "hybrid_llm_validated"
CONTROL_MAX = 10  # filas de control (★): las de orden impar con T1 = T2 = si, las 10 primeras (guía 2.0 §4)
MAX_MARKS_AND_CANDIDATES = 6  # test: marcas + candidatas del agente por oración (guía 2.0 §5)
AGENT_SECTIONS = ("## 1.", "## 3.", "### T2", "## 5.", "## 8.")  # lo que recibe el agente (guía 2.0 §2)

CM02_PROMPT_HEADER = """\
Eres un anotador lingüístico. Vas a proponer marcas y versiones libres para referencias de neutralización de \
oraciones de noticias en español (BBC Mundo), siguiendo exactamente el extracto de la guía que está abajo.

Reglas de trabajo:
- Todo lo que necesitas está en este archivo. No leas ningún otro archivo, no busques nada y no uses otras \
herramientas.
- Para cada oración, una persona ya decidió a ciegas que contiene hechos (T1 = si) y alguna valoración del autor \
(T2 = si). Tu tarea es la de la sección 5 de la guía. Que la persona haya dicho T2 = si no te obliga a marcar: si, \
aplicando la guía, no hay nada marcable fuera de comillas o tienes dudas, devuelve "marcas": [].
- Juzga cada oración sola, sin imaginar el resto del artículo.

# Extracto de la guía de referencias (versión 2.0)
"""
CM02_PROMPT_FORMAT = """\
# Formato de respuesta

Responde solo con un bloque JSON: una lista con un objeto por oración, en el mismo orden que la entrada.

{"sample_id": "...", "marcas": ["...", "..."], "ref_libre": "..."}

- "marcas": subcadenas copiadas literalmente de x (mismas mayúsculas, tildes, comillas, espacios y puntuación), sin \
solaparse y en el orden en que aparecen en x. Lista vacía si no hay nada marcable.
- "ref_libre": la oración completa, según la sección 5. Cadena vacía si "marcas" está vacía.
- Nada de texto fuera del JSON.
"""
CM02_BLIND_HEADER = """\
Eres un anotador lingüístico. Vas a proponer marcas, candidatas y versiones libres para referencias de \
neutralización de oraciones de noticias en español (BBC Mundo), siguiendo exactamente el extracto de la guía que \
está abajo.

Reglas de trabajo:
- Todo lo que necesitas está en este archivo. No leas ningún otro archivo, no busques nada y no uses otras \
herramientas.
- No sabes qué decidió la persona sobre cada oración: decide tú, aplicando la guía, si hay algo marcable. Muchas \
oraciones no tienen valoración del autor; entonces devuelve "marcas": [].
- Tu tarea es la de la sección 5 de la guía, incluidas las candidatas.
- Juzga cada oración sola, sin imaginar el resto del artículo.

# Extracto de la guía de referencias (versión 2.0)
"""
CM02_BLIND_FORMAT = """\
# Formato de respuesta

Responde solo con un bloque JSON: una lista con un objeto por oración, en el mismo orden que la entrada.

{"sample_id": "...", "marcas": ["...", "..."], "candidatas": ["...", "..."], "ref_libre": "..."}

- "marcas": lo que quitarías. Subcadenas copiadas literalmente de x (mismas mayúsculas, tildes, comillas, espacios y \
puntuación), sin solaparse y en el orden en que aparecen en x. Lista vacía si no hay nada marcable.
- "candidatas": otras palabras o grupos dudosos que no quitarías (sección 5). Mismas reglas de copia literal; sin \
solaparse entre sí ni con las marcas; en el orden en que aparecen en x. Entre marcas y candidatas, como máximo 6 por \
oración. Lista vacía si no hay.
- "ref_libre": la oración completa, según la sección 5, para tus marcas. Cadena vacía si "marcas" está vacía.
- Nada de texto fuera del JSON.
"""
CM02_ROUND2_HEADER = """\
Eres un anotador lingüístico. Para cada oración de abajo, una persona ya decidió qué palabras valorativas se \
quitan (marcas_finales) y que borrarlas no basta. En una ronda anterior se propuso una versión libre \
(ref_libre_rechazada; vacía si no la hubo) y la persona la rechazó; su nota dice por qué. Escribe una ref_libre nueva \
siguiendo exactamente el extracto de la guía que está abajo (sección 5, «Versión libre») y atendiendo la nota.

Reglas de trabajo:
- Todo lo que necesitas está en este archivo. No leas ningún otro archivo, no busques nada y no uses otras \
herramientas.
- Las marcas finales ya están decididas: quita o sustituye solo eso.
- Juzga cada oración sola, sin imaginar el resto del artículo.

# Extracto de la guía de referencias (versión 2.0)
"""
CM02_ROUND2_FORMAT = """\
# Formato de respuesta

Responde solo con un bloque JSON: una lista con un objeto por oración, en el mismo orden que la entrada.

{"sample_id": "...", "ref_libre": "..."}

- "ref_libre": la oración completa, según la sección 5 y la nota.
- Nada de texto fuera del JSON.
"""


def guide_extract(text: str, starts=AGENT_SECTIONS) -> str:
    """Secciones de la guía 2.0 que recibe el agente, literales y en su orden (hasta el siguiente encabezado del
    mismo nivel o superior)."""
    lines, out = text.splitlines(), []
    for start in starts:
        i = next(k for k, line in enumerate(lines) if line.startswith(start))
        level = len(start.split()[0])
        j = next((k for k in range(i + 1, len(lines))
                  if lines[k].startswith("#") and len(lines[k].split()[0]) <= level), len(lines))
        out.append("\n".join(lines[i:j]).strip())
    return "\n\n".join(out)


def build_agent_prompt(items: list[dict], round2: bool = False, blind: bool = False) -> str:
    """Prompt completo y determinista: cabecera + extracto de la guía 2.0 + oraciones + formato. Ronda 1: items con
    sample_id y x (blind: test, todas las oraciones, sin T1/T2 y con candidatas; si no, el formato del piloto).
    Ronda 2: además marcas_finales, ref_libre_rechazada y nota."""
    keys = ("sample_id", "x", "marcas_finales", "ref_libre_rechazada", "nota") if round2 else ("sample_id", "x")
    sentences = json.dumps([{k: item[k] for k in keys} for item in items], ensure_ascii=False, indent=1)
    header, tail = ((CM02_ROUND2_HEADER, CM02_ROUND2_FORMAT) if round2 else (CM02_BLIND_HEADER, CM02_BLIND_FORMAT)
                    if blind else (CM02_PROMPT_HEADER, CM02_PROMPT_FORMAT))
    return (header + "\n" + guide_extract(GUIDE2_PATH.read_text(encoding="utf-8")) + "\n\n# Oraciones\n\n"
            + sentences + "\n\n" + tail)


def parse_agent_reply(reply: str, items: list[dict], round2: bool = False, blind: bool = False) -> list[dict]:
    """JSON del agente → lista validada en forma (mismos IDs y orden; tipos correctos). No repara nada."""
    match = regex.search(r"\[.*\]", reply, regex.S)
    assert match, "la respuesta no contiene una lista JSON"
    data = json.loads(match.group(0))
    assert [d["sample_id"] for d in data] == [r["sample_id"] for r in items], "IDs u orden distintos"
    keys = (("ref_libre", "sample_id") if round2 else ("candidatas", "marcas", "ref_libre", "sample_id") if blind
            else ("marcas", "ref_libre", "sample_id"))  # tuplas: huella estable
    for d in data:
        assert tuple(sorted(d)) == keys, d.keys()
        assert isinstance(d["ref_libre"], str)
        for k in ("marcas", "candidatas") if blind else () if round2 else ("marcas",):
            assert isinstance(d[k], list) and all(isinstance(m, str) and m.strip() for m in d[k]), (k, d[k])
    return data


def marks_of(text: str) -> list[str]:
    return [m.strip() for m in text.split(MARK_SEPARATOR) if m.strip()]


def overlap_messages(x: str, marks: list[str]) -> list[tuple]:
    """Marcas que están en X por separado pero no juntas: se solapan (p. ej., comparten una coma). 4.1e solo diría
    «no está en X»; este mensaje dice la causa."""
    return [("ERROR", f"T3: «{f['marca']}» se solapa con otra marca (comparten palabras o puntuación): quita lo "
                      "compartido de una de las dos")
            for f in delete_marked(x, marks)[1] if f["posiciones"] is None and delete_marked(x, [f["marca"]])[1][0][
                "posiciones"]]


def check_marks_and_free(x: str, marks: list[str], free: str, t4: str = "no") -> tuple[list[tuple], str]:
    """Reglas de 4.1e para unas marcas y una ref_libre (T4 = no salvo que se indique). Devuelve (nivel, mensaje)."""
    checked = check_annotation(x, {"hay_hechos": "si", "hay_valoracion_autor": "si",
                                   "palabras_valorativas": f" {MARK_SEPARATOR} ".join(marks), "borrado_vale": t4,
                                   "igual_a_vista_previa": "si" if t4 == "si" else "", "ref_libre": free or x})
    return overlap_messages(x, marks) + [(p["nivel"], f"{p['tarea']}: {p['mensaje']}") for p in checked["problemas"]
                                         if p["nivel"] in ("ERROR", "AVISO")], checked["ref_borrado"]


def candidate_messages(x: str, marks: list[str], candidates: list[str]) -> list[tuple]:
    """Candidatas (test): copia literal, en orden, sin solaparse entre sí ni con las marcas, como máximo
    MAX_MARKS_AND_CANDIDATES entre todo, y las mismas reglas de T3 que una marca (nunca comillas, cifras ni
    negaciones), porque el investigador puede elegirlas."""
    msgs, spans, pos = [], [], 0
    for m in marks:
        k = x.find(m, pos)
        if k >= 0:
            spans.append((k, k + len(m)))
            pos = k + len(m)
    hits = lambda a, b: any(a < e and s < b for s, e in spans)
    pos = 0
    for c in candidates:
        k = x.find(c, pos)
        while k >= 0 and hits(k, k + len(c)):
            k = x.find(c, k + 1)
        if k < 0:
            msgs.append(("ERROR", f"candidata «{c}» no es una copia literal de X en orden y sin solaparse"))
            continue
        spans.append((k, k + len(c)))
        pos = k + len(c)
        found, _ = check_marks_and_free(x, [c], "", t4="si")
        msgs += [(lvl, f"candidata: {m}") for lvl, m in found if m.startswith("T3")]
    if len(marks) + len(candidates) > MAX_MARKS_AND_CANDIDATES:
        msgs.append(("ERROR", f"más de {MAX_MARKS_AND_CANDIDATES} marcas y candidatas"))
    return msgs


def check_proposal(x: str, proposal: dict) -> dict:
    """Comprueba una propuesta de la ronda 1 con las reglas de 4.1e y las del agente: copia literal (subcadena exacta,
    para la vista previa de Excel), sin solapes y en orden; ref_libre vacía si no hay marcas; candidatas si las hay."""
    marks, free = proposal["marcas"], proposal["ref_libre"]
    msgs = candidate_messages(x, marks, proposal.get("candidatas", []))
    if not marks:
        msgs += [("ERROR", "sin marcas, ref_libre debe ir vacía")] if free.strip() else []
        levels = {lvl for lvl, _ in msgs}
        return {"estado": "ERROR" if "ERROR" in levels else "AVISO" if levels else "OK", "mensajes": msgs,
                "ref_borrado": None}
    pos = 0
    for m in marks:
        k = x.find(m, pos)
        if k < 0:
            msgs.append(("ERROR", f"«{m}» no es una copia literal de X en orden y sin solaparse"))
        else:
            pos = k + len(m)
    if not free.strip():
        msgs.append(("ERROR", "falta ref_libre"))
    found, deleted = check_marks_and_free(x, marks, free)
    msgs += [m for m in found if "solo borra" not in m[1]]  # la ref_libre puede ser el borrado reparado (guía §5)
    levels = {lvl for lvl, _ in msgs}
    return {"estado": "ERROR" if "ERROR" in levels else "AVISO" if levels else "OK", "mensajes": msgs,
            "ref_borrado": deleted}


def agent_batch(prefix: str, items: list[dict], record: dict, round2: bool = False, folder: Path = CM02_DIR,
                blind: bool = False, regenerate: bool = True):
    """Un lote del agente (ronda 1 o 2): escribe el prompt si falta; si ya están las propuestas, exige que el prompt
    y las propuestas tengan el hash del registro (se guardan antes de validar) y que pasen el validador sin ERROR.
    blind: formato de test (todas las oraciones, con candidatas). regenerate = False: un lote ya cerrado (el piloto)
    cuyo prompt se escribió con una guía anterior; vale el registrado por su hash y no se compara con uno nuevo.
    Devuelve (propuestas o None, mensaje)."""
    tag = "ronda2" if round2 else "ronda1"
    prompt_key = "prompt_ronda2" if round2 else "prompt"
    prompt_path, props_path = folder / f"{prefix}_{prompt_key}.md", folder / f"{prefix}_propuestas_{tag}.json"
    if regenerate:
        prompt = build_agent_prompt(items, round2, blind)
        if not prompt_path.exists():
            prompt_path.write_text(prompt, encoding="utf-8")
        note = "" if prompt_path.read_text(encoding="utf-8") == prompt else (
            f" (AVISO: {prompt_path.name} no coincide con el que se generaría ahora: cambió la guía o las filas)")
    else:
        assert prompt_path.exists(), f"falta {prompt_path.name} (lote cerrado: no se regenera)"
        note = " (prompt registrado; no se regenera)"
    if not props_path.exists():
        return None, (f"{tag}: falta la respuesta del agente a {prompt_path.name} "
                      f"(sha256 {sha256_file(prompt_path)[:12]}){note}")
    registered = record.get("sha256", {})
    assert sha256_file(prompt_path) == registered.get(prompt_key), f"{prompt_path.name}: hash distinto del registro"
    assert sha256_file(props_path) == registered.get(f"propuestas_{tag}"), \
        f"{props_path.name}: hash distinto del registro"
    props = parse_agent_reply(props_path.read_text(encoding="utf-8"), items, round2, blind)
    states = [state_of(check_marks_and_free(it["x"], it["marcas_finales"], p["ref_libre"])[0], []) if round2
              else check_proposal(it["x"], p)["estado"] for it, p in zip(items, props)]
    bad = [i + 1 for i, s in enumerate(states) if s == "ERROR"]
    assert not bad, f"{tag}: propuestas con ERROR en las filas {bad}: el agente las corrige con el mensaje del validador"
    return props, (f"{tag}: {len(props)} propuestas registradas (sha256 {registered[f'propuestas_{tag}'][:12]}); "
                   f"validador {pd.Series(states).value_counts().to_dict()}{note}")


# --- Estilo común de los libros (como 4.1e: X e IDs bloqueados, listas si/no, ayuda en cada encabezado) -------------
CM02_HELP = {
    **HEADER_HELP,
    "control": "Bloqueada: si en las filas de orden impar (★) con T1 = si y T2 = si, las 10 primeras. Se recalcula "
               "con T1 y T2.",
    "hay_marcas": "Solo filas de control. ¿Marcarías alguna palabra valorativa fuera de comillas? si: cópiala en "
                  "marcas_control.",
    "marcas_control": "Solo si hay_marcas = si: copia de X, literal, cada palabra o grupo (1 a 3 palabras), separados "
                      "por |, con la puntuación que deba irse. Nunca comillas, cifras, negaciones ni hechos.",
    "marca": "Bloqueada: marca propuesta por el agente (copia literal de X).",
    "ok": "¿Esta marca es valoración del autor? si: se borra. no: se queda. Ante la duda: no.",
    "falta": "¿Falta alguna palabra valorativa fuera de comillas? si: cópiala en palabras_añadidas.",
    "palabras_añadidas": "Solo si falta = si: copia de X, literal, cada palabra o grupo, separados por |.",
    "marcas_finales": "Bloqueada: marcas aceptadas + añadidas.",
    "vista_previa": "Bloqueada: X sin las marcas (se recalcula sola).",
    "aplica_t4": "Bloqueada: T4 solo se responde si quedó alguna marca.",
    "borrado_vale": "T4. si: la vista previa es neutral, gramatical y conserva todos los hechos. no: queda rota o "
                    "pierde un hecho (pasa a V2_libre).",
    "aplica": "Bloqueada: si solo cuando T4 = no.",
    "ref_libre_propuesta": "Bloqueada: versión libre propuesta por el agente (vacía: pasa a la ronda 2).",
    "libre_vale": "¿Es una sustitución mínima que conserva los hechos y no toca comillas, cifras, negaciones, verbos "
                  "de habla ni nombres? Si no, explica en notas qué falla.",
    "nota_ronda_1": "Bloqueada: tu nota de la ronda 1.",
    "ref_libre_ronda_2": "Bloqueada: versión libre reescrita por el agente con tu nota.",
    "ref_libre_investigador": "Solo si libre_vale = no: edita sobre la copia de X, quitando o sustituyendo lo mínimo.",
    "notas": "Dudas, rechazos y casos límite. Todas se revisan.",
}
CM02_WIDTHS = {"x": 60, "vista_previa": 55, "ref_libre_propuesta": 60, "ref_libre_ronda_2": 60,
               "ref_libre_investigador": 60, "marcas_finales": 24, "palabras_añadidas": 24, "marcas_control": 30,
               "nota_ronda_1": 30, "notas": 28, "sample_id": 14, "orden": 6, "marca": 18}
CM02_FORMULA_TEST = ('=IF(AND(TRIM(_xlfn.REDUCE("a b c",_xlfn.TEXTSPLIT(_xlfn.TEXTJOIN("|",TRUE,IF(1=1,"b",""),'
                     'IF(1=0,"c",""),"a"),"|"),_xlfn.LAMBDA(_xlpm.s,_xlpm.w,SUBSTITUTE(_xlpm.s,TRIM(_xlpm.w),"",1))))'
                     '="c",SUMPRODUCT(({"si";"no";"si"}="si")*({"si";"si";"si"}="si"))=2),"OK","ERROR")')
CM02_FILLS = {"locked": PatternFill("solid", fgColor="E7E6E6"), "header": PatternFill("solid", fgColor="BDD7EE"),
              "input": PatternFill("solid", fgColor="FFF2CC"),
              "gray": PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")}


def new_book(instructions: tuple, minute_cells: dict, test_cell: str):
    """Libro nuevo con la hoja de instrucciones: minutos editables y prueba de fórmulas de Microsoft 365."""
    wb = Workbook()
    ins = wb.active
    ins.title = "0_instrucciones"
    for line in instructions:
        ins.append(list(line))
    ins.column_dimensions["A"].width, ins.column_dimensions["B"].width = 100, 12
    ins["A1"].font = Font(bold=True)
    for r, line in enumerate(instructions, start=1):
        if line and line[0] == "Cómo trabajar":
            ins[f"A{r}"].font = Font(bold=True)
    for ref in minute_cells.values():
        ins[ref].protection, ins[ref].fill = Protection(locked=False), CM02_FILLS["input"]
    ins[test_cell] = ArrayFormula(test_cell, CM02_FORMULA_TEST)
    ins.protection.sheet = True
    return wb


def fill_sheet(ws, columns: tuple, values: list[dict], editable, choices: tuple, arrays: tuple = ()) -> None:
    """Escribe una hoja de datos: valores, fórmulas matriciales, bloqueo, listas si/no y ayuda en los encabezados."""
    ws.append(list(columns))
    n = len(values)
    for r, vals in enumerate(values, start=2):
        ws.append([vals.get(c) for c in columns])
        for c in arrays:  # matricial: REDUCE recorre todas las marcas sin intersección implícita
            ref = f"{get_column_letter(columns.index(c) + 1)}{r}"
            if vals.get(c):
                ws[ref] = ArrayFormula(ref, vals[c])
        ws.row_dimensions[r].height = 15 * (len(vals.get("x") or "") // 55 + 1) + 4
    for i, column in enumerate(columns, start=1):
        letter = get_column_letter(i)
        base = column.split("_")[0] if regex.fullmatch(r"(marca|ok)_\d+", column) else column
        ws.column_dimensions[letter].width = CM02_WIDTHS.get(base, 11)
        head = ws.cell(1, i)
        head.font, head.fill, head.comment = Font(bold=True), CM02_FILLS["header"], Comment(CM02_HELP[base], "guía")
        for r in range(2, n + 2):
            cell = ws.cell(r, i)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if editable(column, r - 2):
                cell.protection = Protection(locked=False)
            else:
                cell.fill = CM02_FILLS["locked"]
        if column in choices:
            rule = DataValidation(type="list", formula1=f'"{",".join(YES_NO)}"', allow_blank=True,
                                  showErrorMessage=True, errorTitle="Valor no válido", error="Elige si o no")
            ws.add_data_validation(rule)
            rule.add(f"{letter}2:{letter}{n + 1}")
    ws.freeze_panes = "D2"
    ws.protection.sheet = True
    ws.protection.formatColumns = ws.protection.formatRows = False


def gray_rows(ws, columns: tuple, n: int, condition: str, first: str = "A") -> None:
    last = get_column_letter(len(columns))
    ws.conditional_formatting.add(f"{first}2:{last}{n + 1}", FormulaRule(formula=[condition], fill=CM02_FILLS["gray"]))


def save_book(wb, path: Path) -> None:
    wb.calculation.fullCalcOnLoad = True
    tmp = path.with_name(path.name + ".tmp")
    wb.save(tmp)
    os.replace(tmp, path)


def preview_formula(x_ref: str, marks_ref: str, guard: str = "") -> str:
    """X sin las marcas, como en 4.1e (primera aparición, de izquierda a derecha)."""
    cond = f'OR({guard},{marks_ref}="")' if guard else f'{marks_ref}=""'
    return (f'=IF({cond},"",TRIM(_xlfn.REDUCE({x_ref},_xlfn.TEXTSPLIT({marks_ref},"{MARK_SEPARATOR}"),'
            f'_xlfn.LAMBDA(_xlpm.a,_xlpm.w,SUBSTITUTE(_xlpm.a,TRIM(_xlpm.w),"",1)))))')


def read_sheet(wb, name: str, columns: tuple, rows: list[dict]) -> pd.DataFrame:
    """Hoja como DataFrame de texto; exige columnas en su sitio y filas, IDs y X intactos."""
    data = list(wb[name].iter_rows(values_only=True))
    assert tuple(cell_text(v) for v in data[0][:len(columns)]) == columns, f"{name}: columnas cambiadas"
    body = [[cell_text(v) for v in row[:len(columns)]] for row in data[1:] if any(v is not None for v in row)]
    frame = pd.DataFrame(body, columns=list(columns))
    assert list(frame["sample_id"]) == [r["sample_id"] for r in rows], f"{name}: filas u orden cambiados"
    changed = [o for o, a, r in zip(frame["orden"], frame["x"], rows) if a != r["x"]]
    assert not changed, f"{name}: x cambiada en las filas {changed}"
    return frame


def state_of(msgs: list[tuple], pending: list[str], round2: bool = False) -> str:
    levels = {lvl for lvl, _ in msgs}
    return ("ERROR" if "ERROR" in levels else "PENDIENTE" if pending else "RONDA_2" if round2
            else "AVISO" if levels else "OK")


# --- Libro 1 · investigador, a ciegas: T1, T2 y control (guía 2.0 §4) -----------------------------------------------
B1_COLUMNS = {"T1_hechos": TASK_COLUMNS["T1_hechos"], "T2_valoracion": TASK_COLUMNS["T2_valoracion"],
              "C_control": ("orden", "sample_id", "x", "control", "hay_marcas", "marcas_control", "vista_previa",
                            "notas")}
B1_CHOICES = {"T1_hechos": ("hay_hechos",), "T2_valoracion": ("hay_valoracion_autor",), "C_control": ("hay_marcas",)}
B1_MINUTES = {"T1": "B3", "T2": "B4", "C": "B5"}
B1_FORMULA_TEST = "B7"
B1_INSTRUCTIONS = (
    ("Libro 1 · T1, T2 y control, a ciegas (CM02). Guía: anotaciones/guia_referencias_2.md, §4",),
    (),
    ("Minutos de T1 (hoja T1_hechos)", None),
    ("Minutos de T2 (hoja T2_valoracion)", None),
    ("Minutos del control (hoja C_control)", None),
    (),
    ("Prueba de fórmulas (debe decir OK; si muestra un error, avisa)", None),
    (),
    ("Cómo trabajar",),
    ("En test lo rellena Claude con las respuestas del investigador en el chat (ronda 1; guía 2.0 §4), registradas "
     "con hash en test_chat.jsonl. El investigador responde sin LLM, traductor ni corrector.",),
    ("Las columnas grises están bloqueadas; pasa el cursor por cada encabezado para ver su explicación.",),
    ("C_control: solo las filas con control = si (★ con T1 = T2 = si; las demás salen en gris): hay_marcas y, si es "
     "si, las palabras que el investigador quitaría, separadas por |.",),
    ("Nunca se marca: texto entre comillas, cifras, negaciones, verbos de habla ni nombres. Ante la duda, no.",),
)


def star_rows(n: int) -> list[bool]:
    """Filas ★ (se anuncian antes de responder): las de orden impar (1.ª, 3.ª, 5.ª… de la muestra)."""
    return [i % 2 == 0 for i in range(n)]


def control_flags(t1: list[str], t2: list[str]) -> list[bool]:
    """Filas de control: ★ con T1 = T2 = si, las CONTROL_MAX primeras (la misma regla que la fórmula)."""
    flags, rank = [], 0
    for star, a, b in zip(star_rows(len(t1)), t1, t2):
        both = star and a == "si" and b == "si"
        rank += both
        flags.append(both and rank <= CONTROL_MAX)
    return flags


def build_blind_book(rows: list[dict], path: Path) -> None:
    """Libro 1 (nunca sobrescribe): T1 y T2 como en 4.1e; C_control con la marca de control por fórmula y vista
    previa de las marcas propias."""
    assert not path.exists(), f"{path} ya existe: no se sobrescribe"
    assert not any(r["x"].startswith("=") for r in rows), "una X empieza por «=» (Excel la tomaría por fórmula)"
    n = len(rows)
    wb = new_book(B1_INSTRUCTIONS, B1_MINUTES, B1_FORMULA_TEST)
    base = [{"orden": i, "sample_id": r["sample_id"], "x": r["x"]} for i, r in enumerate(rows, start=1)]
    for name in ("T1_hechos", "T2_valoracion"):
        fill_sheet(wb.create_sheet(name), B1_COLUMNS[name], base,
                   lambda c, i: c not in LOCKED_COLUMNS, B1_CHOICES[name])
    a = get_column_letter(B1_COLUMNS["T1_hechos"].index("hay_hechos") + 1)
    b = get_column_letter(B1_COLUMNS["T2_valoracion"].index("hay_valoracion_autor") + 1)
    cols = B1_COLUMNS["C_control"]
    c = {k: get_column_letter(i) for i, k in enumerate(cols, start=1)}
    values = []
    for r, v in enumerate(base, start=2):
        rank = (f"SUMPRODUCT(('T1_hechos'!${a}$2:${a}{r}=\"si\")*('T2_valoracion'!${b}$2:${b}{r}=\"si\")"
                f"*(MOD(${c['orden']}$2:${c['orden']}{r},2)=1))")
        values.append({**v, "control": f"=IF(AND('T1_hechos'!{a}{r}=\"si\",'T2_valoracion'!{b}{r}=\"si\","
                                       f"MOD({c['orden']}{r},2)=1,{rank}<={CONTROL_MAX}),\"si\",\"no aplica\")",
                       "vista_previa": preview_formula(f"{c['x']}{r}", f"{c['marcas_control']}{r}",
                                                       f'{c["control"]}{r}<>"si"')})
    ws = wb.create_sheet("C_control")
    fill_sheet(ws, cols, values, lambda col, i: col in ("hay_marcas", "marcas_control", "notas"),
               B1_CHOICES["C_control"], arrays=("vista_previa",))
    gray_rows(ws, cols, n, f'${c["control"]}2<>"si"')
    save_book(wb, path)


def load_blind_book(path: Path, rows: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Lee el Libro 1: destino por oración (sin_intervencion, vacio o agente), filas de control y sus marcas
    (validadas con 4.1e antes de ver propuestas) y estado (OK, AVISO, ERROR, PENDIENTE)."""
    wb = load_workbook(path, data_only=True)
    sheets = {name: read_sheet(wb, name, cols, rows) for name, cols in B1_COLUMNS.items()}
    t1 = [label(v) for v in sheets["T1_hechos"]["hay_hechos"]]
    t2 = [label(v) for v in sheets["T2_valoracion"]["hay_valoracion_autor"]]
    flags = control_flags(t1, t2)
    cc = sheets["C_control"]
    minutes = {k: cell_text(wb["0_instrucciones"][ref].value) for k, ref in B1_MINUTES.items()}
    minutes["prueba_formulas"] = cell_text(wb["0_instrucciones"][B1_FORMULA_TEST].value)
    out, problems = [], []
    for i, r in enumerate(rows):
        msgs, pending = [], []
        has, marks = label(cc["hay_marcas"].iat[i]), marks_of(cc["marcas_control"].iat[i])
        for name, value in (("hay_hechos", t1[i]), ("hay_valoracion_autor", t2[i]), ("hay_marcas", has)):
            if value and value not in YES_NO:
                msgs.append(("ERROR", f"{name}: valor «{value}» no válido"))
            elif not value and name != "hay_marcas":
                pending.append(name)
        excel_flag = label(cc["control"].iat[i])
        if excel_flag and (excel_flag == "si") != flags[i]:
            msgs.append(("AVISO", "la columna control de Excel no coincide con la regla del notebook: manda el "
                                  "notebook"))
        if flags[i] and not pending:
            if not has:
                pending.append("hay_marcas")
            elif has == "si" and not marks:
                pending.append("marcas_control")
            elif has == "no" and marks:
                msgs.append(("AVISO", "hay_marcas = no pero hay marcas_control: se usan"))
            if marks:
                found, _ = check_marks_and_free(r["x"], marks, "", t4="si")
                msgs += [(lvl, m) for lvl, m in found if m.startswith("T3")]
        elif has or marks:
            msgs.append(("AVISO", "no es fila de control: hay_marcas y marcas_control se ignoran"))
            marks = []
        dest = ("" if t1[i] not in YES_NO or t2[i] not in YES_NO else "sin_intervencion" if t2[i] == "no"
                else "vacio" if t1[i] == "no" else "agente")
        if t1[i] == "no" and t2[i] == "no":
            msgs.append(("AVISO", "sin hechos ni valoración: se copia X (caso raro; revisa)"))
        problems += [{"orden": i + 1, "nivel": lvl, "mensaje": m} for lvl, m in msgs]
        problems += [{"orden": i + 1, "nivel": "PENDIENTE", "mensaje": p} for p in pending]
        out.append({"orden": i + 1, "sample_id": r["sample_id"], "x": r["x"], "t1": t1[i], "t2": t2[i],
                    "destino": dest, "control": flags[i], "marcas_control": marks if flags[i] else [],
                    "estado": state_of(msgs, pending),
                    "notas": " / ".join(f"{k[:2]}: {s['notas'].iat[i]}" for k, s in sheets.items()
                                        if s["notas"].iat[i])})
    return pd.DataFrame(out), pd.DataFrame(problems, columns=["orden", "nivel", "mensaje"]), minutes


# --- Pruebas con oraciones inventadas (MASTER_PLAN §1.2; ninguna procede de un corpus) ------------------------------
def answer_book(path: Path, answers: dict) -> None:
    """Rellena un libro como lo haría el investigador ({hoja: {fila (desde 0): {columna: valor}}}); solo en celdas
    editables."""
    wb = load_workbook(path)
    for name, by_row in answers.items():
        ws = wb[name]
        header = [c.value for c in ws[1]]
        for i, vals in by_row.items():
            for col, value in vals.items():
                cell = ws.cell(i + 2, header.index(col) + 1)
                assert not cell.protection.locked, (name, col, i)
                cell.value = value
    wb.save(path)


B1_CASES = [  # (x, t1, t2, hay_marcas, marcas_control) → control: orden impar (★) con T1 = T2 = si
    ("El incompetente ministro firmó el decreto.", "si", "si", "si", "incompetente"),       # orden 1: control
    ("El ministerio publicó el informe.", "si", "no", "", ""),
    ("El polémico alcalde, por fortuna, renunció.", "si", "si", "no", ""),                   # 3: control, sin marcas
    ("¡Qué vergüenza de gobierno!", "no", "si", "", ""),
    ("El gobierno, increíblemente, aprobó la reforma.", "si", "si", "si", ", increíblemente, | reforma"),  # 5
    ('La diputada calificó el plan de "un desastre absoluto".', "si", "si", "si", "plan"),  # 6: par; se ignora
    ('El brutal régimen calificó la protesta de "un ataque vil".', "si", "si", "si", "vil"),  # 7: control, ERROR
    ("¡Qué desastre!", "no", "si", "", ""),                                                   # 8: T1 = no, vacío
    ("Los vecinos denunciaron el ruido.", "si", "", "", ""),                                  # 9: T2 pendiente
]
with tempfile.TemporaryDirectory() as tmp_dir:
    tmp = Path(tmp_dir)
    # Libro 1
    t_b1_rows = [{"sample_id": f"b1#{i}", "x": x} for i, (x, *_) in enumerate(B1_CASES)]
    build_blind_book(t_b1_rows, tmp / "libro1.xlsx")
    wb = load_workbook(tmp / "libro1.xlsx")
    assert wb["C_control"]["C2"].protection.locked and not wb["C_control"]["E2"].protection.locked
    assert wb["C_control"]["D2"].value.startswith("=IF(AND('T1_hechos'!D2=\"si\"")
    answer_book(tmp / "libro1.xlsx", {
        "T1_hechos": {i: {"hay_hechos": c[1]} for i, c in enumerate(B1_CASES) if c[1]},
        "T2_valoracion": {i: {"hay_valoracion_autor": c[2]} for i, c in enumerate(B1_CASES) if c[2]},
        "C_control": {i: {"hay_marcas": c[3] or None, "marcas_control": c[4] or None} for i, c in enumerate(B1_CASES)}})
    t_blind, t_b1_problems, _ = load_blind_book(tmp / "libro1.xlsx", t_b1_rows)
    assert list(t_blind["control"]) == [True, False, True, False, True, False, True, False, False], \
        list(t_blind["control"])
    assert list(t_blind["destino"]) == ["agente", "sin_intervencion", "agente", "vacio", "agente", "agente", "agente",
                                      "vacio", ""], list(t_blind["destino"])
    assert list(t_blind["estado"]) == ["OK", "OK", "OK", "OK", "OK", "AVISO", "ERROR", "OK", "PENDIENTE"], \
        list(t_blind["estado"])
    assert t_blind.loc[4, "marcas_control"] == [", increíblemente,", "reforma"]
    assert t_blind.loc[5, "marcas_control"] == []  # no es fila de control: se ignora
    assert "comillas" in " ".join(t_b1_problems.loc[t_b1_problems["orden"] == 7, "mensaje"])
    assert control_flags(["si"] * 30, ["si"] * 30).count(True) == CONTROL_MAX
    assert control_flags(["si"] * 30, ["si"] * 30).index(False) == 1 and control_flags(["si"] * 30, ["si"] * 30)[18]
    assert not control_flags(["si"] * 30, ["si"] * 30)[20]  # la 11.ª ★: ya hay 10
    assert overlap_messages("El ministro, por fortuna, firmó el decreto.", [", por fortuna,", "ministro,"])
    assert not overlap_messages("El ministro, por fortuna, firmó el decreto.", [", por fortuna,", "ministro"])

print(t_blind[["orden", "destino", "control", "estado"]].to_string(index=False))
print(f"4.1h OK: Libro 1 con {len(B1_CASES)} casos inventados (destino, filas de control y estado esperados)")