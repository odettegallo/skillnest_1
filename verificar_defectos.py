"""Introduce un defecto en una copia y comprueba si una prueba lo ve.

Uso:
  python verificar_defectos.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORAR = shutil.ignore_patterns(
    "__pycache__",
    ".pytest_cache",
    ".git",
    ".venv",
    "venv",
)


def main(archivo: str, viejo: str, nuevo: str, prueba: str) -> int:
    origen = Path(archivo)
    ruta_prueba = Path(prueba)
    if not origen.exists() or not ruta_prueba.exists():
        print("ERROR no existe el archivo o la prueba indicada")
        return 2

    contenido_original = origen.read_text(encoding="utf-8")
    veces = contenido_original.count(viejo)
    if veces != 1:
        print(f"ERROR el texto aparece {veces} veces en {archivo};")
        print("  usa un fragmento que aparezca exactamente una vez")
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "copia"
        shutil.copytree(".", copia, ignore=IGNORAR)
        destino = copia / archivo
        texto_copia = destino.read_text(encoding="utf-8")
        destino.write_text(texto_copia.replace(viejo, nuevo, 1), encoding="utf-8")

        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", prueba, "-q", "--tb=no"],
            cwd=copia,
            capture_output=True,
            text=True,
        )

    salida_combinada = f"{resultado.stdout}\n{resultado.stderr}"
    fallan = re.findall(r"^FAILED (\S+)", salida_combinada, re.MULTILINE)
    print(f"defecto en {archivo}: {viejo!r} -> {nuevo!r}")
    if fallan:
        print(f"DETECTADO: fallan {len(fallan)} prueba(s) de {prueba}")
        for nombre in fallan:
            print(f"  {nombre.split('::')[-1]}")
        return 0

    print(f"NO DETECTADO: todas las pruebas de {prueba} siguen pasando")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))