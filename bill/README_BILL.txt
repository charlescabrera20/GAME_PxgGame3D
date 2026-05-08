=============================================
  PROJECT XS GAME - Carpeta bill/
  Motor Grafico: PyOpenGL + Pygame
=============================================

DESCRIPCION:
  Esta carpeta contiene todo lo necesario para
  instalar, verificar y diagnosticar el juego.

CONTENIDO:
  requirements.txt  -> Lista de paquetes Python necesarios
  install.py        -> Instalador automatico (doble clic o python install.py)
  debug_check.py    -> Diagnostico completo del entorno grafico

COMO USAR:

  1. INSTALAR DEPENDENCIAS:
     >> python bill/install.py

  2. VERIFICAR QUE TODO ESTE BIEN:
     >> python bill/debug_check.py

  3. CORRER EL JUEGO:
     >> python assets/main.py

DEPENDENCIAS DEL MOTOR GRAFICO:
  - Python 3.8+
  - pygame 2.5+     (ventana, input, audio)
  - PyOpenGL 3.1+   (motor 3D OpenGL)
  - PyOpenGL_accelerate (rendimiento extra)

CONTROLES EN JUEGO:
  WASD / Flechas   -> Mover
  Mouse            -> Camara
  Shift            -> Sprint
  Espacio          -> Saltar
  F1               -> Activar/desactivar debug HUD
  F11              -> Fullscreen
  ESC              -> Salir
=============================================
