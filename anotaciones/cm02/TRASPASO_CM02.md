# Traspaso de CM02: referencias de test de XL-Sum por chat (2026-12-03)

Para: la sesión nueva de Claude Code (razonamiento medio) que hará la anotación de las 50 de test con el investigador.
De: la sesión que diseñó CM02 (proyecto-2a). Lee también `MASTER_PLAN.md` (entrada CM02 en §9, D12a, §3.4.6) y `anotaciones/guia_referencias_2.md`.

## 1. Qué se busca (acordado con el investigador)

- **El investigador aporta el juicio; tú, lo mecánico.** Él solo lee y responde por chat: `s`/`n`, letras o una palabra escrita como le salga. Tú corriges la ortografía y las tildes contra la oración, rellenas los libros .xlsx, lanzas al agente, pasas el validador y registras todo con hash. **Él nunca abre ni sube un Excel.**
- **Se mantiene el detalle por marca:** marcas del agente aceptadas, rechazadas y añadidas; T4; versión libre en ronda 1, ronda 2 o escrita por él; F1 del control.
- **Etiqueta: silver validada** (`hybrid_llm_validated`). No es gold: el contenido de partida es de un LLM y hay un solo anotador.
- **Respuestas cortas y en español.** Sin jerga («T4», «libre_vale»): pregunta en lenguaje llano.

## 2. Formato de cada mensaje de ronda (fijo)

1. **Entendí:** lo que interpretaste de su respuesta anterior; si algo está mal, lo dice en la siguiente.
2. **Título** de la ronda.
3. **Recordatorio:** el criterio y cómo responder.
4. **⚠ Avisos de la guía**, si los hay: por ejemplo, un verbo de decir, una cláusula entera o una palabra entre comillas. Él decide; si no sigue el aviso, se registra.
5. **Oraciones numeradas.** Los cambios se marcan con ~~tachado~~ (lo que se quita) y **negrita** (lo que se pone).
6. **Plantilla en un bloque de código**, para copiar y pegar. Si hay corrección, la plantilla ya trae la oración completa para editarla.

## 3. Rondas

| Ronda | Pregunta (en el recordatorio) | Plantilla | Se rellena en |
|---|---|---|---|
| 1 (2 tandas de 25, **todas antes de ver ninguna candidata**) | «¿Hay alguna palabra con la que el autor opina o juzga, fuera de comillas? Ante la duda, `n`.» `v` = solo opinión, sin hechos. En las oraciones **★** con `s`, escribe también qué quitarías (control). | `1 _  2★ _ …` | Libro 1: T1 (`si`; `no` si `v`), T2 y C_control (hay_marcas, marcas_control) |
| 2 (todas las `s` a la vez) | «Elige las que **sí** son opinión del autor y deben quitarse.» Candidatas a), b)… **sin revelar cuáles quitaría el agente**. `-` = ninguna; `+ palabra` = falta otra. | `2: _` | Libro 2 V1: ok_i de las marcas del agente; las demás candidatas elegidas y los `+` van a falta/palabras_añadidas |
| 3 | «¿Queda bien así? Queda bien si se lee con fluidez, es gramaticalmente correcta, no le falta ningún dato y ya no tiene opinión del autor.» Se muestra la oración **solo quitando**. | `2: _` | V1 borrado_vale (T4) |
| 4 (solo los `n`) | La misma pregunta, sobre la versión **con reemplazo**. Si es `n`: «corrige la oración de abajo con los mínimos cambios, usando las mismas palabras de la original». | `2: _` y debajo la oración | Ver §4 |

**Criterio de la versión libre (díselo cuando corrija):** debe ser lo más parecida posible a la original, con las mismas palabras y en el mismo orden. Solo se quita la opinión, se pone un equivalente neutral y se repara la gramática. Nada de paráfrasis: SARI y edit-F1 comparan palabra por palabra.

## 4. Correspondencia con el código ya probado (4.1h–4.1i, 4.2b)

Se reutilizan los libros, los lectores, el validador, el ensamblado y la congelación. Solo se rellenan desde el chat.

- **Ronda 4, si las marcas finales coinciden con las del agente:** muestra la `ref_libre` de la ronda 1 y su respuesta va a V2 libre_vale.
- **Ronda 4, si las marcas finales no coinciden:** pon V2 libre_vale = `no` con la nota «reescribir para las marcas finales: …». Se lanza la ronda 2 del agente (`agent_batch(..., round2=True)`) y se muestra su versión; la respuesta va a `R2_libre` libre_vale. Si es `n`, su oración editada va a `ref_libre_investigador`.
- **Si en la ronda 4 responde `n` y edita:** pon libre_vale = `no` y su oración como nota. El agente la toma en la ronda 2 y se confirma con un `s` rápido.
- **Cada respuesta suya se guarda textual** en `anotaciones/cm02/test_chat.jsonl`, una línea por mensaje: fecha_utc, ronda, mensaje, sha256 e interpretación. Mismo formato que `piloto_val_chat.jsonl`.

## 5. Cambios de código pendientes (pequeños; en `anotaciones/cm02/borradores/`)

**Ya están en el notebook** (escritos el 2026-12-03 a las 12:15 UTC; copia exacta en `borradores/aplicadas/`):
- el markdown de CM02;
- 4.1h y 4.1i con el mensaje de solapamiento;
- 4.1j;
- 4.1k (congelación);
- 4.2b (flujo de test con sello del Libro 1).

**Pendiente en el notebook:** el AVISO «ref_libre conserva una marca final» de 4.1i. Está en `borradores/cell_41i.py`; compáralo con `borradores/aplicadas/cell_41i.py`.

**Scripts:**
- `run_cells.py` y `sim_42b.py` sirven para probar los borradores.
- `update_nb.py` **ya no sirve**: sus `.orig` son de antes de las 12:15.
- **`restaurar_celdas_cm02.py`** repone las celdas de CM02 si el investigador guarda desde VS Code una versión sin ellas o vieja. Toca solo celdas de CM02 y conserva las salidas de E09; `--dry-run` simula. Cuando cambies una celda de CM02 en el notebook, actualiza su copia en `aplicadas/`.

Falta, según lo acordado:
1. **4.1h, prompt del agente:** el agente trabaja sobre **las 50**, sin saber el T2 del investigador; así se mide la coincidencia en T2. Devuelve `marcas` (las que quitaría), `candidatas` (otras dudosas; en total, como máximo 6 por oración, literales, sin solaparse, en orden) y `ref_libre`. Hay que ajustar `parse_agent_reply` (clave `candidatas`) y `check_proposal` (validar candidatas), y actualizar las pruebas.
2. **4.1h, control:** regla **★ = oraciones de orden impar con T1 = T2 = si, hasta 10**. Cambiar `control_flags`, la fórmula de C_control y las pruebas.
3. **4.2b:** el lote del agente va sobre las 50 filas; el Libro 2 solo sobre las de destino «agente». Añadir al registro el hash de `test_chat.jsonl`. Opcional: añadir a `process_rates` las candidatas ofrecidas y elegidas y la coincidencia en T2 entre el agente (si tiene marcas) y el investigador.
4. **Guía 2.0:** reescribir §2, §4 y §6 como rondas por chat (§1–§3 de este archivo). En §5, añadir `candidatas` a lo que entrega el agente. En §9, las métricas nuevas. Comprobar que el prompt del piloto sigue reproducible (4.1j no debe avisar «no coincide»); §5 sí cambia, y eso es esperado para test.
5. **MASTER_PLAN, CM02:** una nota con la decisión del investigador (2026-12-03): la interfaz humana pasa a rondas por chat, con candidatas, lo del agente oculto y el control ★; el investigador no toca Excel; los libros los rellena el agente. Toca solo el texto de CM02.

## 6. Orden y puertas (no saltarse ninguna)

1. **No escribas `proyecto_nlp.ipynb` mientras corre el test directo de E09** (unas 2,5 h desde las 12:30 UTC aprox.). Espera a que el investigador diga que guardó el notebook con las salidas de E09.
2. En cuanto lo guarde, ejecuta `python3 anotaciones/cm02/borradores/restaurar_celdas_cm02.py`. Si VS Code guardó una versión sin las celdas de CM02, las repone; si no, dice «Nada que reponer». Antes de cualquier otra escritura:
   - relee el archivo;
   - avisa a la sesión de E09 (`proyecto-ba`, por SendMessage) antes y después de escribir.
3. Después de escribir, el investigador hace «Revert File» y ejecuta: 0.1 … 4.1e → 4.1h → 4.1i → 4.1j → **4.1k (congela la guía 2.0 y la huella de CM02; una sola vez)** → 4.2a (sortea la muestra; necesita GPU) → 4.2b.
4. **4.2b** escribe `test_libro1.xlsx` y espera. Haz las rondas 1 (con ★) por chat y rellena el Libro 1. Al volver a ejecutar 4.2b, el Libro 1 se sella y se escribe `test_prompt.md`.
5. **Lanza un subagente de contexto nuevo**, con el modelo del registro (`claude-opus-5-5`). Instrucción: «Lee únicamente <ruta del prompt> con Read y sigue sus instrucciones; ninguna otra herramienta ni archivo; responde solo el JSON».
   - Guarda la respuesta tal cual en `test_propuestas_ronda1.json`.
   - Registra los hashes en `test_registro.json` (formato de `piloto_val_registro.json`) **antes** de mostrar nada.
6. Siguen las rondas 2–4 por chat, re-ejecutando 4.2b entre ellas (lo hace el investigador, o tú con `harness.py` sin escribir el notebook). Termina cuando 4.2b congela `artifacts/metrics/CM02-referencias-test-<clave>/`.
7. Al final, si el investigador quiere, un Excel de resumen.

## 7. Estado al traspasar

- **Piloto en val:** cerrado, 7 de 7 OK. `anotaciones/cm02/piloto_val_*`: libro validado, ronda 2 y registro con hashes.
  - Tasas: 2 marcas del agente propuestas y aceptadas, 0 rechazadas, 5 añadidas por el investigador; T4 = si 3 y T4 = no 1; 1 versión libre en la ronda 2; 3 filas con T2 = si sin marcas válidas.
  - Observación: el investigador añadió más marcas que el agente, varias en conflicto con la guía. Por eso existen los ⚠ avisos.
- **Notebook:** 113 celdas.
  - CM02: markdown en la 98, 4.1h–4.1k en 99–102 y 4.2b en la 105.
  - E09: 4.2a en la 104 y 4.2c–4.2g en 107–111.
  - En el commit de CM02 van solo el markdown y 4.1h–4.1k; 4.2b queda sin comitear, porque depende de 4.2a, que es de E09.
- **Muestra de test (4.2a):** sin sortear. Exige `artifacts/metrics/CM02-guia-*` (lo escribe 4.1k).
- **Commit de CM02** (aprobado por el investigador el 2026-12-03): `anotaciones/cm02/`, la guía 2.0, los cambios de CM02 en MASTER_PLAN y las celdas de CM02 del notebook (markdown y 4.1h–4.1k), sin nada de E09. No se ha hecho push. Lo que hagas después va en commits nuevos, también con su aprobación.
