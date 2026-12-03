"""Instala y abre SaludVital. Uso: doble clic en este archivo o `python iniciar.py`.

La primera vez crea el entorno virtual e instala las dependencias (necesita internet).
Las siguientes veces solo revisa que todo esté y abre el servidor.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
VENV = RAIZ / ".venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def correr(*args):
    subprocess.run([str(a) for a in args], cwd=RAIZ, check=True)


def main():
    if sys.version_info < (3, 8):
        raise SystemExit("Se necesita Python 3.8 o superior.")
    if not PY.exists():
        print("[1/4] Creando entorno virtual...", flush=True)
        correr(sys.executable, "-m", "venv", VENV)
        correr(PY, "-m", "pip", "install", "--upgrade", "pip")
    print("[2/4] Instalando dependencias (la primera vez tarda un poco)...", flush=True)
    correr(PY, "-m", "pip", "install", "-r", "requirements.txt")
    if not (RAIZ / ".env").exists():
        shutil.copy(RAIZ / ".env.example", RAIZ / ".env")
    print("[3/4] Preparando base de datos y datos de ejemplo...", flush=True)
    correr(PY, "manage.py", "migrate")
    correr(PY, "manage.py", "poblar_datos")
    print("[4/4] Listo. Abre http://127.0.0.1:8000/ en el navegador. Para detener el servidor: Ctrl+C.", flush=True)
    try:
        correr(PY, "manage.py", "runserver")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, OSError) as error:
        print(f"\nAlgo falló: {error}\nRevisa el mensaje de arriba.")
        input("Presiona Enter para cerrar...")
        sys.exit(1)
