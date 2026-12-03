"""Ejecuta borradores de celdas (rutas) sobre el namespace del arnés; con --book revisa además un libro del piloto."""
import sys, time
sys.path.insert(0, "/workspace/proyecto/anotaciones/cm02/borradores")
import harness
g = harness.load_namespace()
for path in sys.argv[1:]:
    t = time.time()
    exec(compile(open(path, encoding="utf-8").read(), path, "exec"), g)
    print(f"[{path.rsplit('/', 1)[-1]}: {time.time() - t:.1f} s]")
