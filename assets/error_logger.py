# =============================================
#   PROJECT XS GAMES - error_logger.py
#   Sistema de registro de errores
# =============================================

import traceback
import sys
import os
import datetime

LOG_FILE = "error.txt"

def _timestamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def log_error(message: str, exception: Exception = None, fatal: bool = False):
    """
    Escribe un error en error.txt con timestamp y stack trace.
    Si fatal=True marca el error como critico.
    """
    level = "FATAL" if fatal else "ERROR"
    lines = []
    lines.append(f"\n{'='*60}")
    lines.append(f"[{level}] {_timestamp()}")
    lines.append(f"Mensaje: {message}")
    if exception is not None:
        lines.append(f"Tipo   : {type(exception).__name__}")
        lines.append(f"Detalle: {exception}")
        lines.append("--- Traceback ---")
        lines.append(traceback.format_exc().strip())
    lines.append(f"{'='*60}\n")
    entry = "\n".join(lines)

    # Escribir en archivo
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry)
    except Exception as write_err:
        print(f"[Logger] No se pudo escribir en {LOG_FILE}: {write_err}", file=sys.stderr)

    # Siempre mostrar en consola también
    print(entry, file=sys.stderr)

def log_info(message: str):
    """Log de info/debug (solo consola, no al archivo de errores)."""
    print(f"[INFO] {_timestamp()} - {message}")

def log_warning(message: str):
    """Warning que se guarda en error.txt."""
    line = f"\n[WARNING] {_timestamp()} - {message}\n"
    print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass

def init_log():
    """Crea/limpia el log al inicio del juego."""
    try:
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(f"PROJECT XS GAMES - Log de Errores\n")
            f.write(f"Iniciado: {_timestamp()}\n")
            f.write(f"Python : {sys.version}\n")
            f.write(f"OS     : {os.name} - {sys.platform}\n")
            f.write("="*60 + "\n")
        log_info(f"Logger iniciado -> {LOG_FILE}")
    except Exception as e:
        print(f"[Logger] No se pudo inicializar log: {e}", file=sys.stderr)

def crash_handler(exc_type, exc_value, exc_tb):
    """Hook global para capturar cualquier excepcion no manejada."""
    msg = "Crash no manejado - el juego termino inesperadamente"
    log_error(msg, exc_value, fatal=True)
    # Escribe resumen final
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write("\n[CRASH REPORT]\n")
            traceback.print_exception(exc_type, exc_value, exc_tb, file=f)
    except Exception:
        pass
    # Comportamiento por defecto de Python
    sys.__excepthook__(exc_type, exc_value, exc_tb)
