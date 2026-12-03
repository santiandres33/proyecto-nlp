#### Referencias de XL-Sum según CM02 (guía 2.0): 4.1h–4.1k y 4.2b

Referencias *silver* validadas (`hybrid_llm_validated`; MASTER_PLAN CM02 y D12a):
- el investigador responde T1 y T2 a ciegas;
- un subagente de Claude con contexto nuevo (`claude-opus-5-5`, nunca el Qwen de B/C) propone las marcas y la versión libre;
- el investigador lo valida todo con sí/no.

La guía está en `anotaciones/guia_referencias_2.md`. Estas celdas no cambian 4.1a–4.1g ni la clave del protocolo de E03.

- **Dependencias:** 0.1 → 0.4a → 2.1a → 2.3a → 4.1a → 4.1d → 4.1e. No hacen falta 4.1b, 4.1c, 4.1f ni 4.1g. Sin GPU ni internet.
- **Entradas:**
  - la guía 2.0;
  - para el piloto: `anotaciones/cm02/piloto_val_*` (filas, prompt, propuestas y registro con hashes) y la X de XL-Sum val de E02.
- **Salidas:**
  - Las celdas solo crean libros .xlsx y prompts en `anotaciones/cm02/`, y solo si faltan: nunca se sobrescriben.
  - El agente guarda sus propuestas con el hash en el registro antes de que el investigador las vea.
- **Qué comprobar:**
  - 4.1h y 4.1i terminan con «OK»: prueban con casos inventados el Libro 1, el Libro 2, la ronda 2 y el control.
  - 4.1j muestra el estado de cada oración del piloto. Queda en PENDIENTE hasta que se valida el libro; después muestra las tasas del proceso.
- **Orden:**
  - 4.1h → 4.1i → 4.1j. Cada vez que subas el libro validado, basta con volver a ejecutar 4.1j.
  - 4.1k congela la guía 2.0 y el código de CM02, una sola vez y después del piloto. Sin esa congelación, 4.2a no sortea test (§3.4.6).
  - El flujo de test está en 4.2b, después de 4.2a: Libro 1 → sello del Libro 1 → propuestas → Libro 2 → ronda 2 → referencias congeladas en `artifacts/metrics/CM02-referencias-test-<clave>/`. 4.2b se re-ejecuta tras cada paso y avanza hasta donde se pueda; no lee la ruta de B1 ni imprime textos de test.