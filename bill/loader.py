#!/usr/bin/env python3
# =============================================
#   PROJECT XS GAME - bill/loader.py
#   Inyecta bill/libs/ y assets/ en sys.path
#   y lanza assets/main.py
# =============================================

import sys
import os

BILL_DIR   = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT  = os.path.dirname(BILL_DIR)
LIBS_DIR   = os.path.join(BILL_DIR, "libs")
ASSETS_DIR = os.path.join(GAME_ROOT, "assets")
MAIN_PY    = os.path.join(ASSETS_DIR, "main.py")

# Inyectar libs locales y assets
for path in (LIBS_DIR, ASSETS_DIR):
    if os.path.isdir(path) and path not in sys.path:
        sys.path.insert(0, path)

# Verificar libs criticas
missing = []
for mod in ("pygame", "OpenGL"):
    try:
        __import__(mod)
    except ImportError:
        missing.append(mod)

if missing:
    print(f"[loader] ERROR: Faltan modulos: {missing}")
    print(f"[loader] Ejecuta: python bill/install.py")
    sys.exit(1)

os.chdir(GAME_ROOT)

with open(MAIN_PY, "r", encoding="utf-8") as f:
    code = f.read()

exec(compile(code, MAIN_PY, "exec"), {"__file__": MAIN_PY, "__name__": "__main__"})
