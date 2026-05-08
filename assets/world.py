# =============================================
#   PROJECT XS GAME - world.py
#   PXG 3D ENGINE - Mundo con textura real
# =============================================

import sys
import os

try:
    from OpenGL.GL import *
    from OpenGL.GLU import *
except ImportError as e:
    print(f"[world.py] ERROR: PyOpenGL no instalado -> {e}")
    sys.exit(1)

try:
    import pygame
except ImportError as e:
    print(f"[world.py] ERROR: pygame no instalado -> {e}")
    sys.exit(1)

from settings import WORLD_SIZE
from error_logger import log_error, log_info, log_warning


def _load_texture(path):
    """Carga PNG y lo sube como textura OpenGL. Retorna texture_id o None."""
    try:
        surf = pygame.image.load(path).convert()
        data = pygame.image.tostring(surf, "RGB", True)
        w, h  = surf.get_size()

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S,     GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T,     GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, w, h, 0, GL_RGB, GL_UNSIGNED_BYTE, data)
        glGenerateMipmap(GL_TEXTURE_2D)

        log_info(f"Textura cargada: {os.path.basename(path)} ({w}x{h})")
        return tex_id
    except Exception as e:
        log_warning(f"No se pudo cargar textura {path}: {e}")
        return None


def _find_texture_dir():
    """
    Busca la carpeta de texturas de forma robusta sin importar
    desde donde se ejecute el juego.
    Busca en:
      1. Junto al propio world.py  (assets/textures/...)
      2. Subcarpeta textures/ relativa al CWD
      3. assets/textures/ relativa al CWD
    """
    candidates = [
        # ruta relativa al archivo world.py
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "textures", "RecursoPXG3D", "DarkTextureTest"),
        # ruta relativa al directorio de trabajo
        os.path.join(os.getcwd(), "textures", "RecursoPXG3D", "DarkTextureTest"),
        os.path.join(os.getcwd(), "assets", "textures", "RecursoPXG3D", "DarkTextureTest"),
    ]
    for path in candidates:
        if os.path.isdir(path):
            return path
    return None


def _draw_floor_textured(size, tex_id, tile=40.0):
    half   = size
    height = 1.0

    # --- cara superior con textura ---
    if tex_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glColor3f(1.0, 1.0, 1.0)
    else:
        glDisable(GL_TEXTURE_2D)
        glColor3f(0.35, 0.70, 0.30)

    glBegin(GL_QUADS)
    glTexCoord2f(0.0,  0.0);  glVertex3f(-half, 0.0, -half)
    glTexCoord2f(tile, 0.0);  glVertex3f( half, 0.0, -half)
    glTexCoord2f(tile, tile); glVertex3f( half, 0.0,  half)
    glTexCoord2f(0.0,  tile); glVertex3f(-half, 0.0,  half)
    glEnd()

    # --- lados y base sin textura ---
    glDisable(GL_TEXTURE_2D)
    glBegin(GL_QUADS)

    # base
    glColor3f(0.18, 0.12, 0.08)
    glVertex3f(-half, -height,  half)
    glVertex3f( half, -height,  half)
    glVertex3f( half, -height, -half)
    glVertex3f(-half, -height, -half)

    # lados
    glColor3f(0.22, 0.15, 0.10)
    glVertex3f(-half, -height,  half); glVertex3f( half, -height,  half)
    glVertex3f( half,  0.0,     half); glVertex3f(-half,  0.0,     half)

    glVertex3f( half, -height, -half); glVertex3f(-half, -height, -half)
    glVertex3f(-half,  0.0,   -half); glVertex3f( half,  0.0,   -half)

    glVertex3f( half, -height,  half); glVertex3f( half, -height, -half)
    glVertex3f( half,  0.0,   -half); glVertex3f( half,  0.0,    half)

    glVertex3f(-half, -height, -half); glVertex3f(-half, -height,  half)
    glVertex3f(-half,  0.0,    half); glVertex3f(-half,  0.0,   -half)

    glEnd()


class World:
    def __init__(self):
        self.ground_y  = 0.0
        self.sky_color = (0.53, 0.81, 0.98)
        self.floor_tex = None
        self._load_floor_texture()

    def _load_floor_texture(self):
        tex_dir = _find_texture_dir()
        if tex_dir is None:
            log_warning("Carpeta de texturas no encontrada, usando color solido.")
            return

        log_info(f"Carpeta de texturas: {tex_dir}")

        # Intentar texturas en orden de preferencia
        for name in ("texture_05.png", "texture_04.png", "texture_01.png",
                     "texture_10.png", "texture_11.png"):
            path = os.path.join(tex_dir, name)
            if os.path.exists(path):
                self.floor_tex = _load_texture(path)
                if self.floor_tex:
                    return

        log_warning("Ninguna textura pudo cargarse, usando color solido.")

    def draw(self):
        try:
            glClearColor(self.sky_color[0], self.sky_color[1], self.sky_color[2], 1.0)
            _draw_floor_textured(WORLD_SIZE * 2, self.floor_tex, tile=40.0)
        except Exception as e:
            log_error("Error en World.draw", e)

    def get_ground_y(self, x, z):
        return self.ground_y
