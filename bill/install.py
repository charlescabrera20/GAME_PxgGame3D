#!/usr/bin/env python3
# =============================================
#   PROJECT XS GAME - bill/install.py
#   Instala dependencias LOCALMENTE en bill/libs/
#   NO toca el Python del sistema
# =============================================

import sys
import subprocess
import os

TITLE    = "PXG 3D ENGINE - Instalador LOCAL de dependencias"
BILL_DIR = os.path.dirname(os.path.abspath(__file__))
LIBS_DIR = os.path.join(BILL_DIR, "libs")

PACKAGES = [
    ("pygame",            "pygame>=2.5.0",            "Motor de ventana e input"),
    ("OpenGL",            "PyOpenGL>=3.1.7",           "Motor grafico 3D OpenGL"),
    ("OpenGL_accelerate", "PyOpenGL_accelerate>=3.1.7","Acelerador OpenGL (rendimiento)"),
]

SEP = "=" * 60

def check_local(import_name):
    """Verifica si el paquete esta disponible (sistema o local)."""
    if LIBS_DIR not in sys.path:
        sys.path.insert(0, LIBS_DIR)
    try:
        __import__(import_name)
        return True
    except ImportError:
        return False

def install_pkg_local(pip_name):
    """Instala el paquete dentro de bill/libs/ sin tocar el sistema."""
    os.makedirs(LIBS_DIR, exist_ok=True)
    print(f"    Destino : {LIBS_DIR}")
    print(f"    Comando : pip install {pip_name} --target bill/libs/")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", pip_name,
         "--target", LIBS_DIR, "--upgrade"],
        text=True
    )
    return result.returncode == 0

def main():
    print(SEP)
    print(f"  {TITLE}")
    print(SEP)
    print(f"  Python     : {sys.version}")
    print(f"  Ejecutable : {sys.executable}")
    print(f"  Sistema    : {sys.platform}")
    print(f"  Libs local : {LIBS_DIR}")
    print(SEP)
    print()
    print("  IMPORTANTE: Las librerias se instalan SOLO dentro de")
    print("  bill/libs/  -- el equipo NO se modifica.")
    print()

    errores = []

    for import_name, pip_name, desc in PACKAGES:
        print(f"  [{desc}]")
        if check_local(import_name):
            try:
                mod = __import__(import_name)
                ver = getattr(mod, "__version__", "?")
                print(f"  [  OK  ] {pip_name} ya disponible (v{ver})")
            except Exception:
                print(f"  [  OK  ] {pip_name} ya disponible")
        else:
            print(f"  [ INST ] {pip_name} no encontrado, instalando en bill/libs/ ...")
            ok = install_pkg_local(pip_name)
            if ok:
                print(f"  [  OK  ] {pip_name} instalado en bill/libs/")
            else:
                print(f"  [ERROR ] Fallo al instalar {pip_name}")
                errores.append(pip_name)
        print()

    print(SEP)
    if errores:
        print(f"  ATENCION: {len(errores)} paquete(s) fallaron:")
        for e in errores:
            print(f"    - {e}")
        print()
        print("  Intenta abrir CMD como Administrador y volver a ejecutar.")
    else:
        print("  Todas las dependencias instaladas en bill/libs/")
        print("  El equipo NO fue modificado.")
        print()
        print("  Para jugar ejecuta:")
        print("    Run_GAME.bat")
    print(SEP)
    input("\nPresiona Enter para cerrar...")

if __name__ == "__main__":
    main()
