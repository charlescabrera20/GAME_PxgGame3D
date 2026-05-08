# =============================================
#   PROJECT XS GAMES - player.py
#   Controlador del jugador (MEJORADO + FIX SUELO + FIX CAMARA)
# =============================================

import math
import sys

try:
    import pygame
except ImportError as e:
    print(f"[player.py] ERROR: pygame no instalado -> {e}")
    sys.exit(1)

try:
    from OpenGL.GL import *
    from OpenGL.GLU import *
except ImportError as e:
    print(f"[player.py] ERROR: PyOpenGL no instalado -> {e}")
    sys.exit(1)

from settings import (
    PLAYER_SPEED, PLAYER_SPRINT, MOUSE_SENSITIVITY,
    PLAYER_HEIGHT, GRAVITY, JUMP_FORCE,
    WINDOW_WIDTH, WINDOW_HEIGHT, FOV, NEAR_CLIP, FAR_CLIP
)
from error_logger import log_error, log_warning


class Player:
    def __init__(self):
        self.x = 0.0
        self.y = PLAYER_HEIGHT
        self.z = 5.0

        self.yaw = 0.0
        self.pitch = 0.0

        self.vel_x = 0.0
        self.vel_y = 0.0
        self.vel_z = 0.0

        self.on_ground = False
        self.sprinting = False
        self.alive = True
        self.health = 100

        self.acceleration = 35.0
        self.air_acceleration = 10.0
        self.friction = 12.0
        self.max_speed = PLAYER_SPEED
        self.sprint_multiplier = PLAYER_SPRINT / PLAYER_SPEED

        try:
            pygame.mouse.set_visible(False)
            pygame.event.set_grab(True)
        except Exception as e:
            log_warning(f"No se pudo capturar el mouse: {e}")

    # ----------------------------------------------------------
    def handle_mouse(self, dx, dy):
        try:
            self.yaw += dx * MOUSE_SENSITIVITY
            self.pitch -= dy * MOUSE_SENSITIVITY

            self.pitch = max(-89.0, min(89.0, self.pitch))
            self.yaw %= 360.0
        except Exception as e:
            log_error("Error en handle_mouse", e)

    # ----------------------------------------------------------
    def handle_keys(self, dt):
        try:
            keys = pygame.key.get_pressed()

            speed = self.max_speed
            if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                speed *= self.sprint_multiplier
                self.sprinting = True
            else:
                self.sprinting = False

            rad = math.radians(self.yaw)

            # 🔥 sistema FPS correcto
            forward_x = math.sin(rad)
            forward_z = -math.cos(rad)

            right_x = math.cos(rad)
            right_z = math.sin(rad)

            wish_x, wish_z = 0.0, 0.0

            if keys[pygame.K_w] or keys[pygame.K_UP]:
                wish_x += forward_x
                wish_z += forward_z

            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                wish_x -= forward_x
                wish_z -= forward_z

            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                wish_x -= right_x
                wish_z -= right_z

            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                wish_x += right_x
                wish_z += right_z

            length = math.sqrt(wish_x**2 + wish_z**2)
            if length > 0:
                wish_x /= length
                wish_z /= length

            accel = self.acceleration if self.on_ground else self.air_acceleration

            self.vel_x += wish_x * accel * dt
            self.vel_z += wish_z * accel * dt

            current_speed = math.sqrt(self.vel_x**2 + self.vel_z**2)
            if current_speed > speed:
                scale = speed / current_speed
                self.vel_x *= scale
                self.vel_z *= scale

            # fricción suelo
            if self.on_ground:
                self.vel_x -= self.vel_x * self.friction * dt
                self.vel_z -= self.vel_z * self.friction * dt

                if abs(self.vel_x) < 0.01:
                    self.vel_x = 0
                if abs(self.vel_z) < 0.01:
                    self.vel_z = 0

            self.x += self.vel_x * dt
            self.z += self.vel_z * dt

            if (keys[pygame.K_SPACE] or keys[pygame.K_KP0]) and self.on_ground:
                self.vel_y = JUMP_FORCE
                self.on_ground = False

        except Exception as e:
            log_error("Error en handle_keys", e)

    # ----------------------------------------------------------
    def apply_gravity(self, dt, world):
        try:
            self.vel_y += GRAVITY * dt
            self.y += self.vel_y * dt

            ground_y = world.get_ground_y(self.x, self.z)

            # 🔥 FIX PRECISION (MUY IMPORTANTE)
            if self.y <= ground_y + PLAYER_HEIGHT + 0.001:
                self.y = ground_y + PLAYER_HEIGHT
                self.vel_y = 0.0
                self.on_ground = True
            else:
                self.on_ground = False

        except Exception as e:
            log_error("Error en apply_gravity", e)

    # ----------------------------------------------------------
    def update(self, dt, world, mouse_dx=0, mouse_dy=0):
        if not self.alive:
            return

        try:
            self.handle_mouse(mouse_dx, mouse_dy)
            self.handle_keys(dt)
            self.apply_gravity(dt, world)
        except Exception as e:
            log_error("Error critico en Player.update", e)

    # ----------------------------------------------------------
    def apply_camera(self):
        try:
            glMatrixMode(GL_PROJECTION)
            glLoadIdentity()
            gluPerspective(FOV, WINDOW_WIDTH / WINDOW_HEIGHT, NEAR_CLIP, FAR_CLIP)

            glMatrixMode(GL_MODELVIEW)
            glLoadIdentity()

            # 🔥 FIX CAMARA (lado correcto)
            glRotatef(-self.pitch, 1, 0, 0)
            glRotatef(self.yaw, 0, 1, 0)

            glTranslatef(-self.x, -self.y, -self.z)

        except Exception as e:
            log_error("Error en apply_camera", e)

    # ----------------------------------------------------------
    def get_position(self):
        return (self.x, self.y, self.z)

    def get_debug_info(self):
        return (
            f"Pos: ({self.x:.2f}, {self.y:.2f}, {self.z:.2f}) | "
            f"Vel: ({self.vel_x:.2f}, {self.vel_y:.2f}, {self.vel_z:.2f}) | "
            f"Yaw: {self.yaw:.1f} Pitch: {self.pitch:.1f} | "
            f"Ground: {self.on_ground} Sprint: {self.sprinting}"
        )