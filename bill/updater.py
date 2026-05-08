#!/usr/bin/env python3
# =============================================
#   PROJECT XS GAME - bill/updater.py
#   Auto-updater desde GitHub
# =============================================

import sys
import os
import shutil
import zipfile
import tempfile
import urllib.request
import urllib.error

BILL_DIR  = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.dirname(BILL_DIR)
LIBS_DIR  = os.path.join(BILL_DIR, "libs")

GITHUB_USER = "charlescabrera20"
GITHUB_REPO = "GAME_PxgGame3D"
BRANCH      = "main"

RAW_BASE      = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/{BRANCH}"
VERSION_URL   = f"{RAW_BASE}/version.txt"
ZIP_URL       = f"https://github.com/{GITHUB_USER}/{GITHUB_REPO}/archive/refs/heads/{BRANCH}.zip"
LOCAL_VERSION = os.path.join(GAME_ROOT, "version.txt")

SEP = "=" * 60

def get_local_version():
    try:
        with open(LOCAL_VERSION, "r") as f:
            return f.read().strip()
    except Exception:
        return "0.0.0"

def get_remote_version():
    try:
        req = urllib.request.Request(VERSION_URL, headers={"User-Agent": "PxgGame3D-Updater"})
        with urllib.request.urlopen(req, timeout=8) as r:
            return r.read().decode().strip()
    except Exception as e:
        print(f"  [WARN ] Sin conexion a GitHub: {e}")
        return None

def version_tuple(v):
    try:
        return tuple(int(x) for x in v.split("."))
    except Exception:
        return (0, 0, 0)

def download_and_update():
    print(f"  [ DL  ] Descargando actualizacion desde GitHub...")
    try:
        tmp_zip = os.path.join(tempfile.gettempdir(), "pxg_update.zip")
        req = urllib.request.Request(ZIP_URL, headers={"User-Agent": "PxgGame3D-Updater"})
        with urllib.request.urlopen(req, timeout=60) as r, open(tmp_zip, "wb") as f:
            total = int(r.headers.get("Content-Length", 0))
            downloaded = 0
            while True:
                chunk = r.read(8192)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total:
                    pct = downloaded * 100 // total
                    print(f"\r  [ DL  ] {pct}% ({downloaded//1024} KB)", end="", flush=True)
        print()
        print(f"  [  OK  ] Descarga completada.")
    except Exception as e:
        print(f"  [ERROR] Fallo la descarga: {e}")
        return False

    print(f"  [ UPD ] Aplicando actualizacion...")
    try:
        tmp_dir = os.path.join(tempfile.gettempdir(), "pxg_update_extract")
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
        with zipfile.ZipFile(tmp_zip, "r") as z:
            z.extractall(tmp_dir)

        # ZIP de GitHub extrae como REPO-main/
        extracted = os.path.join(tmp_dir, f"{GITHUB_REPO}-{BRANCH}")
        if not os.path.isdir(extracted):
            subs = [d for d in os.listdir(tmp_dir) if os.path.isdir(os.path.join(tmp_dir, d))]
            if subs:
                extracted = os.path.join(tmp_dir, subs[0])

        # Copiar todo al GAME_ROOT, preservando bill/libs/
        SKIP = {os.path.abspath(os.path.join(GAME_ROOT, "bill", "libs"))}
        for item in os.listdir(extracted):
            src  = os.path.join(extracted, item)
            dest = os.path.join(GAME_ROOT, item)
            if os.path.abspath(dest) in SKIP:
                continue
            if os.path.isdir(src):
                if os.path.exists(dest):
                    shutil.rmtree(dest)
                shutil.copytree(src, dest)
            else:
                shutil.copy2(src, dest)

        shutil.rmtree(tmp_dir, ignore_errors=True)
        os.remove(tmp_zip)
        print(f"  [  OK  ] Actualizacion aplicada.")
        return True
    except Exception as e:
        print(f"  [ERROR] Fallo al aplicar actualizacion: {e}")
        return False

def main():
    print(SEP)
    print("  PXG 3D ENGINE - Verificador de actualizaciones")
    print(SEP)

    local = get_local_version()
    print(f"  Version local  : {local}")
    print(f"  Consultando GitHub...")

    remote = get_remote_version()

    if remote is None:
        print(f"  [WARN ] Sin conexion - usando version local.")
        print(SEP)
        return False

    print(f"  Version remota : {remote}")

    if version_tuple(remote) > version_tuple(local):
        print()
        print(f"  Nueva version disponible: {local} -> {remote}")
        print(SEP)
        ok = download_and_update()
        if ok:
            print()
            print(f"  Juego actualizado a v{remote}!")
            print(f"  Reiniciando automaticamente...")
            print(SEP)
            return True
        else:
            print(f"  [WARN ] Update fallo, usando version local.")
            print(SEP)
            return False
    else:
        print(f"  [  OK  ] Ya tienes la ultima version (v{local}).")
        print(SEP)
        return False

if __name__ == "__main__":
    result = main()
    sys.exit(10 if result else 0)
