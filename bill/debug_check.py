#!/usr/bin/env python3
# =============================================
#   PROJECT XS GAME - bill/debug_check.py
#   Diagnostico completo - PXG 3D ENGINE
#   Ejecutar: python bill/debug_check.py
# =============================================

import sys
import os
import platform

SEP = "=" * 60
OK   = "[  OK  ]"
FAIL = "[ FAIL ]"
WARN = "[ WARN ]"

results = []

print(SEP)
print("  PXG 3D ENGINE - Diagnostico de entorno grafico")
print(SEP)

# --- Python ---
print()
print(">>> PYTHON")
print(f"  Version    : {sys.version}")
print(f"  Plataforma : {platform.system()} {platform.release()} {platform.machine()}")
print(f"  Ejecutable : {sys.executable}")
py_ok = sys.version_info >= (3, 8)
results.append(("Python >= 3.8", py_ok))
print(f"  {OK if py_ok else FAIL} Python {'OK' if py_ok else 'NECESITA 3.8 o superior'}")

# --- pygame ---
print()
print(">>> PYGAME")
try:
    import pygame
    print(f"  {OK} pygame {pygame.version.ver}")
    results.append(("pygame", True))
    try:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.display.init()
        driver = pygame.display.get_driver()
        pygame.display.quit()
        print(f"  {OK} SDL driver: {driver}")
    except Exception as e:
        print(f"  {WARN} SDL driver no disponible: {e}")
except ImportError:
    print(f"  {FAIL} pygame NO instalado")
    print(f"         Instalar: pip install pygame")
    results.append(("pygame", False))

# --- PyOpenGL ---
print()
print(">>> PYOPENGL")
try:
    import OpenGL
    print(f"  {OK} PyOpenGL {OpenGL.__version__}")
    results.append(("PyOpenGL", True))
except ImportError:
    print(f"  {FAIL} PyOpenGL NO instalado")
    print(f"         Instalar: pip install PyOpenGL PyOpenGL_accelerate")
    results.append(("PyOpenGL", False))

try:
    import OpenGL_accelerate
    print(f"  {OK} PyOpenGL_accelerate instalado")
except ImportError:
    print(f"  {WARN} PyOpenGL_accelerate no instalado (opcional pero recomendado)")

# --- Archivos del juego ---
print()
print(">>> ARCHIVOS DEL JUEGO")

# Calcular ruta a assets desde bill/
bill_dir   = os.path.dirname(os.path.abspath(__file__))
game_root  = os.path.dirname(bill_dir)
assets_dir = os.path.join(game_root, "assets")

print(f"  Raiz del juego : {game_root}")
print(f"  Carpeta assets : {assets_dir}")
print()

archivos_criticos = ["main.py", "player.py", "world.py", "settings.py", "error_logger.py"]
for f in archivos_criticos:
    path = os.path.join(assets_dir, f)
    exists = os.path.exists(path)
    print(f"  {OK if exists else FAIL} assets/{f}")
    results.append((f"archivo {f}", exists))

# Texturas
print()
print(">>> TEXTURAS")
tex_root = os.path.join(assets_dir, "textures", "RecursoPXG3D", "DarkTextureTest")
if os.path.isdir(tex_root):
    pngs = [x for x in os.listdir(tex_root) if x.endswith(".png")]
    print(f"  {OK} DarkTextureTest encontrada ({len(pngs)} texturas PNG)")
    for p in sorted(pngs):
        print(f"       {p}")
    results.append(("texturas", True))
else:
    print(f"  {FAIL} DarkTextureTest NO encontrada")
    print(f"         Ruta buscada: {tex_root}")
    results.append(("texturas", False))

# Modulos Python del juego
print()
print(">>> MODULOS PYTHON DEL JUEGO")
sys.path.insert(0, assets_dir)
for mod in ["settings", "error_logger", "player", "world"]:
    try:
        __import__(mod)
        print(f"  {OK} {mod}.py importa correctamente")
        results.append((f"modulo {mod}", True))
    except Exception as e:
        print(f"  {FAIL} {mod}.py ERROR: {e}")
        results.append((f"modulo {mod}", False))

# --- Resumen ---
print()
print(SEP)
print("  RESUMEN")
print(SEP)
passed = sum(1 for _, ok in results if ok)
total  = len(results)
print(f"  Pasaron : {passed}/{total}")
fallos = [name for name, ok in results if not ok]
if fallos:
    print()
    print("  Problemas encontrados:")
    for name in fallos:
        print(f"    - {name}")
    print()
    print("  Ejecuta  bill/install.py  para instalar lo que falta.")
else:
    print()
    print(f"  {OK} Todo listo para jugar!")
    print("  Ejecuta Run_GAME.bat o: python assets/main.py")
print(SEP)
input("
Presiona Enter para cerrar...")
