# =============================================
#   PROJECT XS GAME - main.py
#   Bucle principal del juego PxgGame3D
# =============================================

import sys
import os

# --- Logger PRIMERO ---
from error_logger import init_log, log_error, log_info, log_warning, crash_handler
sys.excepthook = crash_handler
init_log()

# --- Banner consola ---
BANNER = r"""
  ____            _           _   __  ______    _____
 |  _ \ _ __ ___ (_) ___  ___| |_  \ \/ / __|  / ____|
 | |_) | '__/ _ \| |/ _ \/ __| __|  \  /\__ \ | |  __
 |  __/| | | (_) | |  __/ (__| |_   /  \___) || |_| |
 |_|   |_|  \___// |\___|\___|\__| /_/\_\____/  \_____|
               |__/        Project XS GAME
"""
print(BANNER)
log_info("Iniciando Project XS GAME - PxgGame3D...")

# --- Dependencias criticas ---
try:
    import pygame
    log_info(f"pygame {pygame.version.ver} OK")
except ImportError as e:
    log_error("pygame no instalado. Ejecuta: pip install pygame", e, fatal=True)
    input("Presiona Enter para cerrar...")
    sys.exit(1)

try:
    from OpenGL.GL  import *
    from OpenGL.GLU import *
    log_info("PyOpenGL OK")
except ImportError as e:
    log_error("PyOpenGL no instalado. Ejecuta: pip install PyOpenGL PyOpenGL_accelerate", e, fatal=True)
    input("Presiona Enter para cerrar...")
    sys.exit(1)

# --- Modulos del juego ---
try:
    from settings import (
        WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT,
        FULLSCREEN, FPS_TARGET, SHOW_FPS, SHOW_DEBUG
    )
    from player import Player
    from world  import World
    from splash import show_splash
except Exception as e:
    log_error("Error al importar modulos del juego", e, fatal=True)
    input("Presiona Enter para cerrar...")
    sys.exit(1)


# =============================================
#   HUD
# =============================================
def _render_hud(screen_surf, font, clock, player, show_debug):
    try:
        fps = clock.get_fps()
        if SHOW_FPS:
            fps_text = font.render(f"FPS: {fps:.0f}", True, (220, 220, 50))
            screen_surf.blit(fps_text, (8, 8))
        if show_debug:
            debug = player.get_debug_info()
            dbg_text = font.render(debug, True, (180, 230, 180))
            screen_surf.blit(dbg_text, (8, 30))
        cross = font.render("+", True, (255, 255, 255))
        cx = WINDOW_WIDTH  // 2 - cross.get_width()  // 2
        cy = WINDOW_HEIGHT // 2 - cross.get_height() // 2
        screen_surf.blit(cross, (cx, cy))
    except Exception as e:
        log_error("Error en _render_hud", e)


# =============================================
#   INIT VENTANA
# =============================================
def init_window():
    """Ventana normal para el splash (sin OpenGL)."""
    try:
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        try:
            icon_path = os.path.join("assets", "logo.png")
            if os.path.exists(icon_path):
                icon = pygame.image.load(icon_path)
                pygame.display.set_icon(icon)
        except Exception as e:
            log_warning(f"No se pudo cargar el icono: {e}")
        flags = pygame.DOUBLEBUF | pygame.HWSURFACE
        if FULLSCREEN:
            flags |= pygame.FULLSCREEN
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), flags)
        log_info(f"Ventana splash creada: {WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        return screen
    except Exception as e:
        log_error("Error al crear ventana splash", e, fatal=True)
        return None


def reinit_opengl():
    """Re-crea la ventana con contexto OpenGL tras el splash."""
    try:
        flags = pygame.OPENGL | pygame.DOUBLEBUF
        if FULLSCREEN:
            flags |= pygame.FULLSCREEN
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), flags)
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LESS)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)
        glShadeModel(GL_SMOOTH)
        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_LINEAR)
        glFogfv(GL_FOG_COLOR, [0.08, 0.08, 0.14, 1.0])
        glFogf(GL_FOG_START,  40.0)
        glFogf(GL_FOG_END,   120.0)
        log_info("OpenGL re-inicializado")
        return screen
    except Exception as e:
        log_error("Error al re-inicializar OpenGL", e, fatal=True)
        return None


# =============================================
#   BUCLE PRINCIPAL
# =============================================
def run():
    screen = init_window()
    if screen is None:
        log_error("No se pudo crear la ventana.", fatal=True)
        input("Presiona Enter para cerrar...")
        sys.exit(1)

    # -- SPLASH SCREEN --
    try:
        continuar, _ = show_splash(screen, WINDOW_WIDTH, WINDOW_HEIGHT)
        if not continuar:
            log_info("Juego cerrado desde la pantalla de inicio.")
            pygame.quit()
            return
    except Exception as e:
        log_error("Error en splash screen", e)

    # -- Re-crear con OpenGL --
    screen = reinit_opengl()
    if screen is None:
        log_error("No se pudo inicializar OpenGL.", fatal=True)
        input("Presiona Enter para cerrar...")
        sys.exit(1)

    try:
        player = Player()
        world  = World()
        font   = pygame.font.SysFont("monospace", 16)
        clock  = pygame.time.Clock()
    except Exception as e:
        log_error("Error al crear Player/World", e, fatal=True)
        input("Presiona Enter para cerrar...")
        sys.exit(1)

    show_debug = SHOW_DEBUG
    running    = True
    log_info("Bucle principal iniciado. F1=debug  ESC=salir")

    while running:
        try:
            dt = clock.tick(FPS_TARGET) / 1000.0
            dt = min(dt, 0.05)
        except Exception as e:
            log_warning(f"Error en clock.tick: {e}")
            dt = 0.016

        mouse_dx, mouse_dy = 0, 0
        try:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_F1:
                        show_debug = not show_debug
                    elif event.key == pygame.K_F11:
                        try:
                            flags = pygame.OPENGL | pygame.DOUBLEBUF
                            if not (pygame.display.get_surface().get_flags() & pygame.FULLSCREEN):
                                flags |= pygame.FULLSCREEN
                            pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), flags)
                        except Exception as e:
                            log_warning(f"Error fullscreen: {e}")
                elif event.type == pygame.MOUSEMOTION:
                    mouse_dx, mouse_dy = event.rel
        except Exception as e:
            log_error("Error procesando eventos", e)

        # 🔥 FIX AQUI (se pasa world)
        try:
            player.update(dt, world, mouse_dx, mouse_dy)
        except Exception as e:
            log_error("Error en player.update", e)

        try:
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            player.apply_camera()
            world.draw()
        except Exception as e:
            log_error("Error en render OpenGL", e)

        try:
            hud_surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            hud_surf.fill((0, 0, 0, 0))
            _render_hud(hud_surf, font, clock, player, show_debug)
            pygame.display.get_surface().blit(hud_surf, (0, 0))
        except Exception as e:
            log_warning(f"Error en HUD: {e}")

        try:
            pygame.display.flip()
        except Exception as e:
            log_error("Error en display.flip", e)
            running = False

    try:
        pygame.mouse.set_visible(True)
        pygame.event.set_grab(False)
        pygame.quit()
        log_info("Project XS GAME cerrado correctamente.")
    except Exception as e:
        log_warning(f"Error al cerrar pygame: {e}")


# =============================================
#   ENTRY POINT
# =============================================
if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        log_info("Cerrado por el usuario (Ctrl+C).")
        sys.exit(0)
    except SystemExit:
        pass
    except Exception as e:
        log_error("Crash fatal en main", e, fatal=True)
        try:
            import pygame; pygame.quit()
        except Exception:
            pass
        print("\n[!] El juego crasheo. Revisa error.txt para detalles.")
        input("Presiona Enter para cerrar...")
        sys.exit(1)