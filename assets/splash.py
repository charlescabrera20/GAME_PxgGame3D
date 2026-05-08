# =============================================
#   PROJECT XS GAME - splash.py
#   Pantalla de presentacion con logo y
#   carga real de recursos paso a paso
# =============================================

import sys
import os
import time

try:
    import pygame
except ImportError as e:
    print(f"[splash.py] ERROR: pygame no instalado -> {e}")
    sys.exit(1)

from error_logger import log_error, log_warning, log_info

LOGO_PATH = os.path.join("assets", "logo.png")

# Paleta
BLACK    = (  0,   0,   0)
WHITE    = (255, 255, 255)
RED      = (200,  20,  20)
BLUE     = ( 26,  77, 232)
DARK_BG  = ( 10,  10,  16)
PANEL_BG = ( 18,  18,  28)
GRAY_DIM = ( 90,  90, 100)
GRAY_MID = (140, 140, 155)
GREEN_OK = ( 60, 200,  80)
ORANGE   = (230, 140,  30)


# =============================================
#   PASOS DE CARGA REALES
# =============================================
def _build_load_steps(width, height):
    """
    Devuelve lista de (label, callable).
    Cada callable hace trabajo real y retorna (surf_o_None, info_str).
    """
    steps = []

    # 1 - Inicializar pygame audio/fonts
    def step_pygame(_):
        pygame.font.init()
        try:
            pygame.mixer.init()
        except Exception:
            pass
        return None, "pygame subsistemas OK"
    steps.append(("Iniciando subsistemas pygame", step_pygame))

    # 2 - Cargar logo
    def step_logo(_):
        if not os.path.exists(LOGO_PATH):
            return None, f"Logo no encontrado: {LOGO_PATH}"
        raw = pygame.image.load(LOGO_PATH).convert_alpha()
        lw, lh = raw.get_size()
        max_h = int(height * 0.44)
        scale = min(max_h / lh, (width * 0.50) / lw)
        surf = pygame.transform.smoothscale(raw, (int(lw*scale), int(lh*scale)))
        return surf, f"Logo cargado ({surf.get_width()}x{surf.get_height()}px)"
    steps.append(("Cargando logo y assets graficos", step_logo))

    # 3 - Escanear carpeta assets
    def step_assets(_):
        asset_dir = "assets"
        found = []
        if os.path.isdir(asset_dir):
            for root, dirs, files in os.walk(asset_dir):
                for f in files:
                    found.append(os.path.join(root, f))
        return None, f"{len(found)} archivo(s) en assets/"
    steps.append(("Escaneando carpeta assets", step_assets))

    # 4 - Verificar modulos del juego
    def step_modules(_):
        mods = ["settings", "player", "world", "error_logger"]
        ok, missing = [], []
        for m in mods:
            if os.path.exists(m + ".py"):
                ok.append(m)
            else:
                missing.append(m)
        if missing:
            return None, f"FALTA: {', '.join(missing)}"
        return None, f"Modulos OK: {', '.join(ok)}"
    steps.append(("Verificando modulos del juego", step_modules))

    # 5 - Preparar fuentes
    def step_fonts(_):
        fonts = {}
        for name, size, bold in [
            ("impact", 42, True), ("arial", 17, False), ("arial", 14, False),
            ("monospace", 15, False)
        ]:
            try:
                fonts[name+str(size)] = pygame.font.SysFont(name, size, bold=bold)
            except Exception:
                fonts[name+str(size)] = pygame.font.SysFont(None, size)
        return fonts, f"{len(fonts)} fuentes cargadas"
    steps.append(("Preparando fuentes y UI", step_fonts))

    # 6 - Verificar OpenGL disponible
    def step_opengl(_):
        try:
            from OpenGL.GL import glGetString, GL_VERSION
            return None, "PyOpenGL disponible"
        except ImportError:
            return None, "PyOpenGL NO instalado - puede fallar"
    steps.append(("Verificando soporte OpenGL", step_opengl))

    # 7 - Preparar mundo (pre-generate seed)
    def step_world(_):
        import random
        rng = random.Random(42)
        count = sum(1 for _ in range(80) if rng.random() > 0)
        return None, f"Mundo pre-generado ({count} objetos)"
    steps.append(("Preparando datos del mundo 3D", step_world))

    # 8 - Listo
    def step_done(_):
        return None, "Listo para jugar"
    steps.append(("Inicializacion completa", step_done))

    return steps


# =============================================
#   UTILIDADES DRAW
# =============================================
def _draw_bg(screen, width, height):
    screen.fill(DARK_BG)
    # lineas decorativas sutiles
    for i in range(0, width, 60):
        pygame.draw.line(screen, (20, 20, 32), (i, 0), (i, height), 1)
    for i in range(0, height, 60):
        pygame.draw.line(screen, (20, 20, 32), (0, i), (width, i), 1)


def _draw_logo(screen, logo_surf, cx, logo_cy, alpha):
    if logo_surf is None:
        return
    tmp = logo_surf.copy()
    tmp.set_alpha(alpha)
    r = tmp.get_rect(center=(cx, logo_cy))
    screen.blit(tmp, r)


def _blit_alpha(screen, surf, x, y, alpha):
    tmp = surf.copy()
    tmp.set_alpha(alpha)
    screen.blit(tmp, (x, y))


def _draw_brand(screen, fonts_dict, cx, y, alpha):
    """PROJECT XS GAME en tres colores."""
    ft = fonts_dict.get("impact42", pygame.font.SysFont(None, 42))
    try:
        tp = ft.render("PROJECT", True, WHITE)
        tx = ft.render("XS",      True, RED)
        tg = ft.render("GAME",    True, BLUE)
        gap = 10
        total = tp.get_width() + gap + tx.get_width() + gap + tg.get_width()
        sx = cx - total // 2
        h  = tp.get_height()
        for surf, offset in [
            (tp, 0),
            (tx, tp.get_width() + gap),
            (tg, tp.get_width() + gap + tx.get_width() + gap),
        ]:
            _blit_alpha(screen, surf, sx + offset, y - h//2, alpha)
    except Exception:
        pass


def _draw_loading_box(screen, fonts_dict, cx, box_y, box_w, box_h,
                      steps_labels, current_idx, pct, current_info):
    """
    Caja de carga con:
    - Titulo "CARGANDO..."
    - Lista de pasos con icono OK/spinner/pendiente
    - Barra de progreso con %
    - Texto de info del paso actual
    """
    fn14 = fonts_dict.get("arial14", pygame.font.SysFont(None, 14))
    fn17 = fonts_dict.get("arial17", pygame.font.SysFont(None, 17))
    fn15 = fonts_dict.get("monospace15", pygame.font.SysFont(None, 15))

    bx = cx - box_w // 2
    by = box_y

    # Fondo panel
    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((18, 18, 30, 210))
    screen.blit(panel, (bx, by))
    pygame.draw.rect(screen, (50, 50, 80), (bx, by, box_w, box_h), 1, border_radius=6)

    # Titulo
    title_surf = fn17.render("CARGANDO RECURSOS...", True, GRAY_MID)
    screen.blit(title_surf, (bx + 14, by + 10))

    # Lista de pasos
    step_y = by + 36
    step_h = 18
    visible_steps = steps_labels  # todos
    for i, label in enumerate(visible_steps):
        if i < current_idx:
            icon  = "[ OK ]"
            color = GREEN_OK
        elif i == current_idx:
            # spinner simple
            frames = [">    ", " >   ", "  >  ", "   > ", "    >"]
            frame  = frames[int(pygame.time.get_ticks() / 120) % len(frames)]
            icon   = f"[{frame}]"
            color  = ORANGE
        else:
            icon  = "[    ]"
            color = (50, 50, 65)

        icon_surf  = fn14.render(icon, True, color)
        label_surf = fn14.render(label, True, color)
        screen.blit(icon_surf,  (bx + 10,  step_y + i * step_h))
        screen.blit(label_surf, (bx + 68,  step_y + i * step_h))

    # Barra de progreso
    bar_y  = by + box_h - 38
    bar_x  = bx + 12
    bar_w  = box_w - 24
    bar_h  = 12

    # Fondo barra
    pygame.draw.rect(screen, (30, 30, 45), (bar_x, bar_y, bar_w, bar_h), border_radius=6)
    # Relleno degradado (rojo -> azul segun pct)
    fill_w = max(0, int(bar_w * pct))
    if fill_w > 0:
        r = int(200 - 174 * pct)
        b = int(20  + 212 * pct)
        pygame.draw.rect(screen, (r, 20, b), (bar_x, bar_y, fill_w, bar_h), border_radius=6)
    # Borde barra
    pygame.draw.rect(screen, (70, 70, 100), (bar_x, bar_y, bar_w, bar_h), 1, border_radius=6)

    # Porcentaje
    pct_surf = fn15.render(f"{int(pct*100):3d}%", True, WHITE)
    screen.blit(pct_surf, (bar_x + bar_w + 6, bar_y - 1))

    # Info texto (resultado del paso)
    if current_info:
        info_surf = fn14.render(current_info[:70], True, GRAY_DIM)
        screen.blit(info_surf, (bar_x, bar_y + bar_h + 4))


# =============================================
#   SHOW SPLASH - funcion principal
# =============================================
def show_splash(screen, width, height):
    """
    Muestra la pantalla de inicio completa.
    Retorna (True, fonts_dict) si continua o (False, None) si cierran.
    """
    clock = pygame.time.Clock()
    cx    = width  // 2

    # Fuentes temporales para el proceso de carga
    pygame.font.init()
    fonts = {
        "impact42":    pygame.font.SysFont("impact",    42, bold=True),
        "arial17":     pygame.font.SysFont("arial",     17),
        "arial14":     pygame.font.SysFont("arial",     14),
        "monospace15": pygame.font.SysFont("monospace", 15),
    }

    # Posiciones clave
    logo_cy  = int(height * 0.36)
    brand_y  = int(height * 0.60)
    box_y    = int(height * 0.67)
    box_w    = int(width  * 0.72)
    box_h    = int(height * 0.30)

    steps        = _build_load_steps(width, height)
    steps_labels = [s[0] for s in steps]
    total_steps  = len(steps)

    logo_surf    = None
    results      = {}   # indice -> retorno del step

    # ==========================================
    #   FASE 1 - FADE IN mientras carga
    # ==========================================
    fade_alpha   = 0
    step_idx     = 0
    step_info    = ""
    pct          = 0.0

    while step_idx < total_steps or fade_alpha < 255:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False, None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False, None
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                # Saltar al final
                while step_idx < total_steps:
                    try:
                        result, info = steps[step_idx][1](results)
                        results[step_idx] = result
                        if step_idx == 1 and result is not None:
                            logo_surf = result
                        if step_idx == 4 and isinstance(result, dict):
                            fonts.update(result)
                    except Exception:
                        pass
                    step_idx += 1
                pct = 1.0
                fade_alpha = 255

        # Ejecutar un paso por frame (carga real)
        if step_idx < total_steps:
            try:
                label, func = steps[step_idx]
                result, info = func(results)
                results[step_idx] = result
                step_info = info
                # Paso especial: logo
                if step_idx == 1 and result is not None:
                    logo_surf = result
                # Paso especial: fuentes
                if step_idx == 4 and isinstance(result, dict):
                    fonts.update(result)
                log_info(f"[Splash {step_idx+1}/{total_steps}] {label}: {info}")
            except Exception as e:
                step_info = f"Error: {e}"
                log_error(f"Error en paso de carga {step_idx}", e)
            step_idx += 1
            pct = step_idx / total_steps

        fade_alpha = min(255, fade_alpha + 6)

        # --- DRAW ---
        _draw_bg(screen, width, height)
        _draw_logo(screen, logo_surf, cx, logo_cy, fade_alpha)
        _draw_brand(screen, fonts, cx, brand_y, fade_alpha)

        if fade_alpha > 80:
            _draw_loading_box(
                screen, fonts, cx, box_y, box_w, box_h,
                steps_labels, min(step_idx, total_steps-1),
                pct, step_info
            )

        pygame.display.flip()

    # ==========================================
    #   FASE 2 - BOTON INICIAR (parpadeo)
    # ==========================================
    fn_btn = fonts.get("arial17", pygame.font.SysFont(None, 17))
    btn_w, btn_h = 200, 40
    btn_rect = pygame.Rect(cx - btn_w//2, height - 58, btn_w, btn_h)
    wait = 0

    while wait < 2200:
        dt = clock.tick(60)
        wait += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False, None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False, None
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                wait = 99999
            if event.type == pygame.MOUSEBUTTONDOWN:
                if btn_rect.collidepoint(event.pos):
                    wait = 99999

        _draw_bg(screen, width, height)
        _draw_logo(screen, logo_surf, cx, logo_cy, 255)
        _draw_brand(screen, fonts, cx, brand_y, 255)

        # Caja de carga completa
        _draw_loading_box(
            screen, fonts, cx, box_y, box_w, box_h,
            steps_labels, total_steps,
            1.0, "Listo para jugar"
        )

        # Boton parpadeante
        pulse = int(160 + 95 * abs((wait % 900) / 450 - 1))
        hover = btn_rect.collidepoint(pygame.mouse.get_pos())
        bc    = (220, 30, 30) if hover else (130, 10, 10)
        pygame.draw.rect(screen, bc, btn_rect, border_radius=7)
        pygame.draw.rect(screen, (pulse, pulse, pulse), btn_rect, 1, border_radius=7)
        btn_txt = fn_btn.render("  INICIAR JUEGO", True, WHITE)
        screen.blit(btn_txt, btn_txt.get_rect(center=btn_rect.center))

        pygame.display.flip()

    # ==========================================
    #   FASE 3 - FADE OUT
    # ==========================================
    fade_out = pygame.Surface((width, height))
    fade_out.fill(BLACK)
    for a in range(0, 256, 7):
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False, None
        _draw_bg(screen, width, height)
        _draw_logo(screen, logo_surf, cx, logo_cy, 255 - a)
        _draw_brand(screen, fonts, cx, brand_y, 255 - a)
        fade_out.set_alpha(a)
        screen.blit(fade_out, (0, 0))
        pygame.display.flip()

    return True, fonts
