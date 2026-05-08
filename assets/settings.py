# =============================================
#   PROJECT XS GAMES - settings.py
#   Configuracion global del juego (AUTO FULL HD)
# =============================================

import pygame

# Inicializar solo para obtener resolucion real
pygame.init()
_display_info = pygame.display.Info()

# Ventana
WINDOW_TITLE  = "Project XS GAME - PxgGame3D"

# 🔥 AUTO RESOLUCION NATIVA (SE ADAPTA SOLO)
WINDOW_WIDTH  = _display_info.current_w
WINDOW_HEIGHT = _display_info.current_h

FULLSCREEN    = True
FPS_TARGET    = 60

# OpenGL
NEAR_CLIP     = 0.1
FAR_CLIP      = 500.0
FOV           = 70.0

# Jugador
PLAYER_SPEED      = 5.0
PLAYER_SPRINT     = 9.0
MOUSE_SENSITIVITY = 0.15
PLAYER_HEIGHT     = 1.75
GRAVITY           = -9.8
JUMP_FORCE        = 5.0

# Mundo
WORLD_SIZE   = 50
CHUNK_SIZE   = 16
RENDER_DIST  = 8

# Debug
SHOW_FPS     = True
SHOW_DEBUG   = False

# Archivos
LOG_FILE     = "error.txt"
ASSETS_DIR   = "assets"