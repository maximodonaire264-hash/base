"""
DEFENSA DE BASE - MUNDO ABIERTO
================================
Controlas a un soldado que se mueve libremente por un mapa grande
para proteger VARIOS POBLADOS PROPIOS de las bases enemigas repartidas
por el mapa.

Cada poblado se organiza en 4 SECTORES alrededor de su centro:
  - MILITAR   (arriba):    torres de defensa
  - COMERCIAL (derecha):   mercados (generan oro pasivo)
  - CIVIL     (abajo):     casas (mas vida total del poblado)
  - TRABAJO   (izquierda): talleres (generan oro pasivo)
Los muros no pertenecen a ningun sector: se pueden levantar en
cualquier punto alrededor de un poblado, formando un perimetro.

Caracteristicas:
  - 4 tipos de enemigos: normal, rapido, tanque y a distancia.
  - Varias bases enemigas que generan tropas sin parar; se pueden
    destruir a tiros o con soldados para debilitar al enemigo.
  - Dos poblados propios desde el inicio (uno principal y un puesto
    avanzado), cada uno con sus propios sectores para expandirse.
  - Construccion de mas casas, mercados, talleres, torres y muros.
  - Cuartel: entrena soldados aliados (normal / rapido / tanque).
    La partida arranca con un anillo de muros y 10 soldados normales.
  - Panel de gestion del poblado (tecla P).
  - Menu de inicio.

Controles:
  - W A S D o FLECHAS: mover al personaje
  - MOUSE: apuntar
  - CLIC IZQUIERDO o ESPACIO: disparar
  - E: reparar / reconstruir la estructura mas cercana
  - U: mejorar la casa mas cercana (mas vida maxima)
  - T: construir TORRE (sector Militar)
  - G: construir MURO (sin sector, en cualquier lado del poblado)
  - C: construir CASA (sector Civil)
  - M: construir MERCADO (sector Comercial, da oro pasivo)
  - K: construir TALLER (sector Trabajo, da oro pasivo)
  - 1 / 2 / 3: entrenar soldado normal / rapido / tanque (en un cuartel)
  - P: panel de gestion del poblado
  - R: reiniciar cuando termine la partida
  - ESC: salir

Requisitos:
  pip install pygame

Ejecutar:
  python base_defense.py
"""

import pygame
import random
import math
import sys

# ----------------------------------------------------------------------
# CONFIGURACION GENERAL
# ----------------------------------------------------------------------
ANCHO, ALTO = 900, 650
MUNDO_ANCHO, MUNDO_ALTO = 2600, 2000
FPS = 60

# Colores
NEGRO        = (10, 10, 15)
BLANCO       = (240, 240, 240)
GRIS         = (100, 100, 110)
GRIS_CLARO   = (150, 150, 160)
GRIS_OSCURO  = (55, 55, 65)
VERDE        = (60, 200, 100)
VERDE_OSCURO = (35, 110, 55)
VERDE_PASTO  = (46, 92, 58)
VERDE_PASTO2 = (40, 84, 52)
ROJO         = (230, 60, 60)
NARANJA      = (240, 150, 40)
AMARILLO     = (250, 220, 80)
AZUL         = (80, 160, 240)
AZUL_OSCURO  = (40, 90, 150)
MORADO       = (180, 90, 220)
MARRON       = (120, 80, 50)
MARRON_OSC   = (90, 60, 35)
TECHO        = (170, 70, 60)
CIAN         = (90, 220, 210)
ROJO_OSCURO  = (140, 40, 40)
MAGENTA      = (200, 80, 220)
ORO_COLOR    = (255, 210, 60)

pygame.init()
pygame.display.set_caption("Defensa de Base - Mundo Abierto")
pantalla = pygame.display.set_mode((ANCHO, ALTO))
reloj = pygame.time.Clock()

fuente_titulo = pygame.font.SysFont("arial", 50, bold=True)
fuente_grande = pygame.font.SysFont("arial", 44, bold=True)
fuente_media  = pygame.font.SysFont("arial", 26, bold=True)
fuente_chica  = pygame.font.SysFont("arial", 18)
fuente_mini   = pygame.font.SysFont("arial", 15, bold=True)


def dist(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


def obtener_sector(dx, dy):
    """Devuelve el sector (Militar/Comercial/Civil/Trabajo) segun el
    angulo del punto respecto al centro de un poblado."""
    angulo = math.degrees(math.atan2(dy, dx))
    if -135 <= angulo < -45:
        return "Militar"
    elif -45 <= angulo < 45:
        return "Comercial"
    elif 45 <= angulo < 135:
        return "Civil"
    else:
        return "Trabajo"


SECTOR_COLOR = {"Militar": (230, 110, 110), "Comercial": ORO_COLOR,
                "Civil": VERDE, "Trabajo": NARANJA}
SECTOR_REQUERIDO = {"torre": "Militar", "casa": "Civil",
                     "mercado": "Comercial", "taller": "Trabajo"}
NOMBRES_CONSTRUCCION = {"torre": "Torre", "muro": "Muro", "casa": "Casa",
                         "mercado": "Mercado", "taller": "Taller"}


# ----------------------------------------------------------------------
# CAMARA
# ----------------------------------------------------------------------
class Camara:
    def __init__(self):
        self.x = 0
        self.y = 0

    def actualizar(self, objetivo_x, objetivo_y):
        self.x = objetivo_x - ANCHO // 2
        self.y = objetivo_y - ALTO // 2
        self.x = max(0, min(self.x, MUNDO_ANCHO - ANCHO))
        self.y = max(0, min(self.y, MUNDO_ALTO - ALTO))

    def aplicar(self, x, y):
        return x - self.x, y - self.y


# ----------------------------------------------------------------------
# JUGADOR
# ----------------------------------------------------------------------
class Jugador:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radio = 16
        self.velocidad = 4.2
        self.vida_max = 100
        self.vida = self.vida_max
        self.angulo = 0.0
        self.cooldown = 0
        self.cooldown_max = 12
        self.invulnerable = 0
        self.oro = 90

    def mover(self, dx, dy):
        largo = math.hypot(dx, dy)
        if largo > 0:
            dx, dy = dx / largo, dy / largo
        self.x += dx * self.velocidad
        self.y += dy * self.velocidad
        self.x = max(self.radio, min(MUNDO_ANCHO - self.radio, self.x))
        self.y = max(self.radio, min(MUNDO_ALTO - self.radio, self.y))

    def apuntar(self, mundo_mx, mundo_my):
        self.angulo = math.atan2(mundo_my - self.y, mundo_mx - self.x)

    def actualizar(self):
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.invulnerable > 0:
            self.invulnerable -= 1

    def puede_disparar(self):
        return self.cooldown <= 0

    def disparar(self):
        self.cooldown = self.cooldown_max
        vx = math.cos(self.angulo) * 12
        vy = math.sin(self.angulo) * 12
        px = self.x + math.cos(self.angulo) * (self.radio + 5)
        py = self.y + math.sin(self.angulo) * (self.radio + 5)
        return Proyectil(px, py, vx, vy, "jugador", 1)

    def recibir_dano(self, cantidad):
        if self.invulnerable <= 0:
            self.vida = max(0, self.vida - cantidad)
            self.invulnerable = 30

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        color = AZUL if self.invulnerable == 0 or (self.invulnerable // 4) % 2 == 0 else BLANCO
        pygame.draw.circle(superficie, color, (int(sx), int(sy)), self.radio)
        pygame.draw.circle(superficie, BLANCO, (int(sx), int(sy)), self.radio, 2)
        fx = sx + math.cos(self.angulo) * (self.radio + 14)
        fy = sy + math.sin(self.angulo) * (self.radio + 14)
        pygame.draw.line(superficie, AMARILLO, (sx, sy), (fx, fy), 4)


# ----------------------------------------------------------------------
# PROYECTIL
# ----------------------------------------------------------------------
class Proyectil:
    def __init__(self, x, y, vx, vy, dueño, dano):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.dueño = dueño  # "jugador" (incluye torres) o "enemigo"
        self.dano = dano
        self.radio = 5 if dueño == "jugador" else 6

    def actualizar(self):
        self.x += self.vx
        self.y += self.vy

    def fuera_de_rango(self):
        return not (-50 <= self.x <= MUNDO_ANCHO + 50 and -50 <= self.y <= MUNDO_ALTO + 50)

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        if -10 <= sx <= ANCHO + 10 and -10 <= sy <= ALTO + 10:
            color = AMARILLO if self.dueño == "jugador" else MAGENTA
            pygame.draw.circle(superficie, color, (int(sx), int(sy)), self.radio)


# ----------------------------------------------------------------------
# ORO (recolectable)
# ----------------------------------------------------------------------
class Oro:
    def __init__(self, x, y, valor):
        self.x, self.y = x, y
        self.valor = valor
        self.radio = 7
        self.fase = random.uniform(0, math.pi * 2)

    def actualizar(self):
        self.fase += 0.15

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        if -15 <= sx <= ANCHO + 15 and -15 <= sy <= ALTO + 15:
            offset = math.sin(self.fase) * 3
            pygame.draw.circle(superficie, ORO_COLOR, (int(sx), int(sy + offset)), self.radio)
            pygame.draw.circle(superficie, (150, 110, 10), (int(sx), int(sy + offset)), self.radio, 1)


# ----------------------------------------------------------------------
# ESTRUCTURA BASE
# ----------------------------------------------------------------------
class Estructura:
    def __init__(self, x, y, ancho, alto, vida_max, nombre):
        self.x, self.y = x, y
        self.ancho, self.alto = ancho, alto
        self.rect = pygame.Rect(int(x - ancho / 2), int(y - alto / 2), ancho, alto)
        self.vida_max = vida_max
        self.vida = vida_max
        self.nombre = nombre
        self.destruido = False

    def recibir_dano(self, cantidad):
        if not self.destruido:
            self.vida = max(0, self.vida - cantidad)
            if self.vida <= 0:
                self.destruido = True

    def costo_reparacion(self):
        if self.destruido:
            return max(60, self.vida_max)
        faltante = self.vida_max - self.vida
        return math.ceil(faltante / 3)

    def reparar(self):
        self.destruido = False
        self.vida = self.vida_max

    def punto_mas_cercano(self, x, y):
        cx = max(self.rect.left, min(x, self.rect.right))
        cy = max(self.rect.top, min(y, self.rect.bottom))
        return cx, cy


# ----------------------------------------------------------------------
# EDIFICIO (casa, mejorable) - sector Civil
# ----------------------------------------------------------------------
class Edificio(Estructura):
    def __init__(self, x, y, ancho, alto, nombre="Casa"):
        super().__init__(x, y, ancho, alto, 120, nombre)
        self.nivel = 1
        self.nivel_max = 3

    def costo_mejora(self):
        if self.nivel >= self.nivel_max:
            return None
        return 100 + 60 * (self.nivel - 1)

    def mejorar(self):
        self.vida_max += 60
        self.vida = self.vida_max
        self.nivel += 1

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.rect.x, self.rect.y)
        rect_pantalla = pygame.Rect(sx, sy, self.ancho, self.alto)
        if (rect_pantalla.right < 0 or rect_pantalla.left > ANCHO or
                rect_pantalla.bottom < 0 or rect_pantalla.top > ALTO):
            return
        if self.destruido:
            pygame.draw.rect(superficie, MARRON_OSC, rect_pantalla, border_radius=3)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topleft, rect_pantalla.bottomright, 3)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topright, rect_pantalla.bottomleft, 3)
            return

        color_pared = MARRON if self.nivel == 1 else ((150, 100, 60) if self.nivel == 2 else (180, 130, 70))
        pygame.draw.rect(superficie, color_pared, rect_pantalla, border_radius=3)
        pygame.draw.rect(superficie, MARRON_OSC, rect_pantalla, width=2, border_radius=3)
        techo = [
            (rect_pantalla.left - 6, rect_pantalla.top),
            (rect_pantalla.right + 6, rect_pantalla.top),
            (rect_pantalla.centerx, rect_pantalla.top - self.alto * 0.55),
        ]
        color_techo = TECHO if self.nivel < 3 else (90, 170, 220)
        pygame.draw.polygon(superficie, color_techo, techo)
        pygame.draw.polygon(superficie, NEGRO, techo, 2)
        pw, ph = self.ancho * 0.22, self.alto * 0.4
        puerta = pygame.Rect(0, 0, pw, ph)
        puerta.midbottom = rect_pantalla.midbottom
        pygame.draw.rect(superficie, (60, 40, 25), puerta)

        for i in range(self.nivel):
            cx = rect_pantalla.left + 10 + i * 14
            cy = rect_pantalla.top - self.alto * 0.55 - 24
            pygame.draw.circle(superficie, AMARILLO, (cx, cy), 4)

        barra_ancho = self.ancho
        barra_x = rect_pantalla.left
        barra_y = rect_pantalla.top - self.alto * 0.55 - 14
        proporcion = self.vida / self.vida_max
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, (40, 40, 40), (barra_x, barra_y, barra_ancho, 6))
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 6))


# ----------------------------------------------------------------------
# TORRE DE DEFENSA - sector Militar
# ----------------------------------------------------------------------
class Torre(Estructura):
    def __init__(self, x, y):
        super().__init__(x, y, 34, 34, 80, "Torre")
        self.rango = 260
        self.dano = 1
        self.cooldown = 0
        self.cooldown_max = 45
        self.angulo = 0.0

    def actualizar(self, enemigos):
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.destruido or not enemigos:
            return None
        objetivo = min(
            (e for e in enemigos if dist(self.x, self.y, e.x, e.y) <= self.rango),
            key=lambda e: dist(self.x, self.y, e.x, e.y), default=None)
        if objetivo is None:
            return None
        self.angulo = math.atan2(objetivo.y - self.y, objetivo.x - self.x)
        if self.cooldown <= 0:
            self.cooldown = self.cooldown_max
            vx = math.cos(self.angulo) * 9
            vy = math.sin(self.angulo) * 9
            return Proyectil(self.x, self.y, vx, vy, "jugador", self.dano)
        return None

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        if not (-40 <= sx <= ANCHO + 40 and -40 <= sy <= ALTO + 40):
            return
        if self.destruido:
            pygame.draw.rect(superficie, MARRON_OSC, (sx - 15, sy - 10, 30, 20))
            pygame.draw.line(superficie, NEGRO, (sx - 15, sy - 10), (sx + 15, sy + 10), 3)
            pygame.draw.line(superficie, NEGRO, (sx + 15, sy - 10), (sx - 15, sy + 10), 3)
            return
        pygame.draw.rect(superficie, GRIS_OSCURO, (sx - 16, sy - 8, 32, 20), border_radius=3)
        pygame.draw.rect(superficie, GRIS_CLARO, (sx - 16, sy - 8, 32, 20), 2, border_radius=3)
        pygame.draw.circle(superficie, AZUL_OSCURO, (int(sx), int(sy - 10)), 12)
        pygame.draw.circle(superficie, GRIS_CLARO, (int(sx), int(sy - 10)), 12, 2)
        cx = sx + math.cos(self.angulo) * 18
        cy = sy - 10 + math.sin(self.angulo) * 18
        pygame.draw.line(superficie, NEGRO, (sx, sy - 10), (cx, cy), 5)

        barra_ancho = 34
        barra_x = sx - barra_ancho / 2
        barra_y = sy - 34
        proporcion = self.vida / self.vida_max
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, (40, 40, 40), (barra_x, barra_y, barra_ancho, 5))
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 5))


# ----------------------------------------------------------------------
# MURO DE DEFENSA (sin sector)
# ----------------------------------------------------------------------
class Muro(Estructura):
    def __init__(self, x, y):
        super().__init__(x, y, 46, 20, 150, "Muro")

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.rect.x, self.rect.y)
        rect_pantalla = pygame.Rect(sx, sy, self.ancho, self.alto)
        if (rect_pantalla.right < 0 or rect_pantalla.left > ANCHO or
                rect_pantalla.bottom < 0 or rect_pantalla.top > ALTO):
            return
        if self.destruido:
            pygame.draw.rect(superficie, MARRON_OSC, rect_pantalla, border_radius=2)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topleft, rect_pantalla.bottomright, 2)
            return
        pygame.draw.rect(superficie, GRIS, rect_pantalla, border_radius=2)
        pygame.draw.rect(superficie, GRIS_OSCURO, rect_pantalla, width=2, border_radius=2)
        for i in range(1, 3):
            ly = rect_pantalla.top + i * (self.alto // 3)
            pygame.draw.line(superficie, GRIS_OSCURO, (rect_pantalla.left, ly), (rect_pantalla.right, ly), 1)

        barra_ancho = self.ancho
        barra_x = rect_pantalla.left
        barra_y = rect_pantalla.top - 12
        proporcion = self.vida / self.vida_max
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, (40, 40, 40), (barra_x, barra_y, barra_ancho, 5))
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 5))


# ----------------------------------------------------------------------
# CUARTEL (entrena soldados) - sector Militar
# ----------------------------------------------------------------------
class Cuartel(Estructura):
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, 160, "Cuartel")

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.rect.x, self.rect.y)
        rect_pantalla = pygame.Rect(sx, sy, self.ancho, self.alto)
        if (rect_pantalla.right < 0 or rect_pantalla.left > ANCHO or
                rect_pantalla.bottom < 0 or rect_pantalla.top > ALTO):
            return
        if self.destruido:
            pygame.draw.rect(superficie, MARRON_OSC, rect_pantalla, border_radius=3)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topleft, rect_pantalla.bottomright, 3)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topright, rect_pantalla.bottomleft, 3)
            return
        pygame.draw.rect(superficie, (90, 100, 60), rect_pantalla, border_radius=3)
        pygame.draw.rect(superficie, (50, 60, 30), rect_pantalla, width=2, border_radius=3)
        techo = pygame.Rect(rect_pantalla.left - 6, rect_pantalla.top - 14, self.ancho + 12, 16)
        pygame.draw.rect(superficie, (60, 70, 40), techo)
        mastil_x = rect_pantalla.centerx
        pygame.draw.line(superficie, (80, 80, 80),
                          (mastil_x, rect_pantalla.top - 14), (mastil_x, rect_pantalla.top - 40), 3)
        pygame.draw.polygon(superficie, ROJO, [
            (mastil_x, rect_pantalla.top - 40),
            (mastil_x + 18, rect_pantalla.top - 34),
            (mastil_x, rect_pantalla.top - 28)])

        barra_ancho = self.ancho
        barra_x = rect_pantalla.left
        barra_y = rect_pantalla.top - 50
        proporcion = self.vida / self.vida_max
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, (40, 40, 40), (barra_x, barra_y, barra_ancho, 6))
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 6))


# ----------------------------------------------------------------------
# MERCADO (da oro pasivo) - sector Comercial
# ----------------------------------------------------------------------
class Mercado(Estructura):
    INGRESO_POR_SEGUNDO = 2

    def __init__(self, x, y):
        super().__init__(x, y, 70, 55, 100, "Mercado")

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.rect.x, self.rect.y)
        rect_pantalla = pygame.Rect(sx, sy, self.ancho, self.alto)
        if (rect_pantalla.right < 0 or rect_pantalla.left > ANCHO or
                rect_pantalla.bottom < 0 or rect_pantalla.top > ALTO):
            return
        if self.destruido:
            pygame.draw.rect(superficie, MARRON_OSC, rect_pantalla, border_radius=3)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topleft, rect_pantalla.bottomright, 2)
            return
        pygame.draw.rect(superficie, (200, 190, 150), rect_pantalla, border_radius=3)
        pygame.draw.rect(superficie, (120, 100, 60), rect_pantalla, width=2, border_radius=3)
        toldo = pygame.Rect(rect_pantalla.left - 4, rect_pantalla.top - 12, self.ancho + 8, 14)
        franja = 4
        for i, x_ in enumerate(range(toldo.left, toldo.right, franja)):
            color_f = ORO_COLOR if i % 2 == 0 else BLANCO
            pygame.draw.rect(superficie, color_f, (x_, toldo.top, franja, toldo.height))
        pygame.draw.rect(superficie, NEGRO, toldo, 1)

        barra_ancho = self.ancho
        barra_x = rect_pantalla.left
        barra_y = rect_pantalla.top - 26
        proporcion = self.vida / self.vida_max
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, (40, 40, 40), (barra_x, barra_y, barra_ancho, 5))
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 5))


# ----------------------------------------------------------------------
# TALLER (da oro pasivo) - sector Trabajo
# ----------------------------------------------------------------------
class Taller(Estructura):
    INGRESO_POR_SEGUNDO = 1

    def __init__(self, x, y):
        super().__init__(x, y, 70, 55, 100, "Taller")

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.rect.x, self.rect.y)
        rect_pantalla = pygame.Rect(sx, sy, self.ancho, self.alto)
        if (rect_pantalla.right < 0 or rect_pantalla.left > ANCHO or
                rect_pantalla.bottom < 0 or rect_pantalla.top > ALTO):
            return
        if self.destruido:
            pygame.draw.rect(superficie, MARRON_OSC, rect_pantalla, border_radius=3)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topleft, rect_pantalla.bottomright, 2)
            return
        pygame.draw.rect(superficie, (110, 110, 120), rect_pantalla, border_radius=3)
        pygame.draw.rect(superficie, (60, 60, 70), rect_pantalla, width=2, border_radius=3)
        techo = pygame.Rect(rect_pantalla.left - 4, rect_pantalla.top - 12, self.ancho + 8, 14)
        pygame.draw.rect(superficie, NARANJA, techo)
        pygame.draw.rect(superficie, NEGRO, techo, 1)
        chimenea = pygame.Rect(rect_pantalla.right - 16, rect_pantalla.top - 28, 8, 18)
        pygame.draw.rect(superficie, (80, 80, 80), chimenea)

        barra_ancho = self.ancho
        barra_x = rect_pantalla.left
        barra_y = rect_pantalla.top - 26
        proporcion = self.vida / self.vida_max
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, (40, 40, 40), (barra_x, barra_y, barra_ancho, 5))
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 5))


# ----------------------------------------------------------------------
# BASE ENEMIGA
# ----------------------------------------------------------------------
class BaseEnemiga(Estructura):
    def __init__(self, x, y):
        super().__init__(x, y, 80, 80, 140, "Base Enemiga")
        self.temporizador_spawn = random.randint(0, 60)
        self.recompensa_oro = 120
        self.recompensa_puntos = 300

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.rect.x, self.rect.y)
        rect_pantalla = pygame.Rect(sx, sy, self.ancho, self.alto)
        if (rect_pantalla.right < 0 or rect_pantalla.left > ANCHO or
                rect_pantalla.bottom < 0 or rect_pantalla.top > ALTO):
            return
        if self.destruido:
            pygame.draw.rect(superficie, (40, 30, 30), rect_pantalla, border_radius=4)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topleft, rect_pantalla.bottomright, 3)
            pygame.draw.line(superficie, NEGRO, rect_pantalla.topright, rect_pantalla.bottomleft, 3)
            return
        centro = rect_pantalla.center
        puntos = [
            (rect_pantalla.left, rect_pantalla.bottom),
            (rect_pantalla.right, rect_pantalla.bottom),
            (centro[0], rect_pantalla.top),
        ]
        pygame.draw.polygon(superficie, ROJO_OSCURO, puntos)
        pygame.draw.polygon(superficie, NEGRO, puntos, 2)
        pygame.draw.line(superficie, (60, 60, 60),
                          (centro[0], rect_pantalla.top), (centro[0], rect_pantalla.top - 26), 3)
        pygame.draw.polygon(superficie, NEGRO, [
            (centro[0], rect_pantalla.top - 26),
            (centro[0] + 16, rect_pantalla.top - 20),
            (centro[0], rect_pantalla.top - 14)])

        barra_ancho = self.ancho
        barra_x = rect_pantalla.left
        barra_y = rect_pantalla.top - 40
        proporcion = self.vida / self.vida_max
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, (40, 40, 40), (barra_x, barra_y, barra_ancho, 6))
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 6))

        nombre = fuente_mini.render("Base Enemiga", True, BLANCO)
        superficie.blit(nombre, (rect_pantalla.centerx - nombre.get_width() // 2, barra_y - 18))


# ----------------------------------------------------------------------
# ENEMIGO (4 tipos: normal, rapido, tanque, distancia)
# ----------------------------------------------------------------------
ESTADISTICAS_ENEMIGO = {
    "normal": dict(radio=(13, 18), vel_mult=1.0, vida_base=1, vida_oleada=3,
                    dano=10, colores=[ROJO, MORADO, NARANJA], oro=(5, 10)),
    "rapido": dict(radio=(9, 12), vel_mult=1.9, vida_base=1, vida_oleada=6,
                    dano=6, colores=[CIAN], oro=(3, 6)),
    "tanque": dict(radio=(26, 32), vel_mult=0.55, vida_base=4, vida_oleada=2,
                    dano=22, colores=[ROJO_OSCURO], oro=(15, 25)),
    "distancia": dict(radio=(14, 17), vel_mult=0.9, vida_base=1, vida_oleada=4,
                    dano=9, colores=[MAGENTA], oro=(8, 14)),
}


class Enemigo:
    def __init__(self, x, y, oleada, tipo="normal"):
        self.x, self.y = x, y
        self.tipo = tipo
        stats = ESTADISTICAS_ENEMIGO[tipo]
        self.velocidad = (random.uniform(1.0, 1.5) + oleada * 0.06) * stats["vel_mult"]
        self.radio = random.randint(*stats["radio"])
        self.vida_max = stats["vida_base"] + oleada // stats["vida_oleada"]
        self.vida = self.vida_max
        self.color = random.choice(stats["colores"])
        self.dano = stats["dano"]
        self.oro_min, self.oro_max = stats["oro"]
        self.objetivo = None
        self.cooldown_ataque = 0
        self.rango_disparo = 260
        self.rango_melee = 30

    def elegir_objetivo(self, estructuras, jugador):
        vivas = [e for e in estructuras if not e.destruido]
        if not vivas:
            self.objetivo = jugador
            return
        self.objetivo = min(vivas, key=lambda e: dist(self.x, self.y, e.x, e.y))

    def _pos_objetivo(self):
        if isinstance(self.objetivo, Estructura):
            return self.objetivo.punto_mas_cercano(self.x, self.y)
        return self.objetivo.x, self.objetivo.y

    def actualizar(self, estructuras, jugador):
        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        if self.objetivo is None or (isinstance(self.objetivo, Estructura) and self.objetivo.destruido):
            self.elegir_objetivo(estructuras, jugador)

        ox, oy = self._pos_objetivo()
        d = dist(self.x, self.y, ox, oy)

        if self.tipo == "distancia":
            if d > self.rango_disparo:
                dx, dy = (ox - self.x) / d, (oy - self.y) / d
                self.x += dx * self.velocidad
                self.y += dy * self.velocidad
            elif self.cooldown_ataque <= 0:
                self.cooldown_ataque = 70
                dx, dy = (ox - self.x) / max(d, 0.001), (oy - self.y) / max(d, 0.001)
                return ("disparo", dx, dy)
            return None
        else:
            if d > self.rango_melee:
                dx, dy = (ox - self.x) / d, (oy - self.y) / d
                self.x += dx * self.velocidad
                self.y += dy * self.velocidad
                return None
            elif self.cooldown_ataque <= 0:
                self.cooldown_ataque = 40
                return ("melee", self.objetivo)
            return None

    def recibir_impacto(self):
        self.vida -= 1
        return self.vida <= 0

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        if -40 <= sx <= ANCHO + 40 and -40 <= sy <= ALTO + 40:
            pygame.draw.circle(superficie, self.color, (int(sx), int(sy)), self.radio)
            pygame.draw.circle(superficie, NEGRO, (int(sx), int(sy)), self.radio, 2)
            if self.tipo == "tanque":
                pygame.draw.circle(superficie, NEGRO, (int(sx), int(sy)), self.radio - 6, 2)
            if self.vida_max > 1:
                ancho = self.radio * 2
                x0 = sx - self.radio
                y0 = sy - self.radio - 10
                pygame.draw.rect(superficie, (40, 40, 40), (x0, y0, ancho, 5))
                pygame.draw.rect(superficie, VERDE, (x0, y0, ancho * (self.vida / self.vida_max), 5))


# ----------------------------------------------------------------------
# SOLDADO (tropa aliada entrenada en un cuartel)
# ----------------------------------------------------------------------
ESTADISTICAS_SOLDADO = {
    "normal": dict(radio=14, vida=40, hits=1, dano_base=8, cooldown=45, vel=1.7, color=AZUL, costo=50),
    "rapido": dict(radio=10, vida=18, hits=1, dano_base=5, cooldown=25, vel=2.8, color=CIAN, costo=40),
    "tanque": dict(radio=22, vida=100, hits=2, dano_base=18, cooldown=55, vel=1.0, color=AZUL_OSCURO, costo=90),
}


class Soldado:
    def __init__(self, x, y, tipo, punto_base):
        self.x, self.y = x, y
        self.tipo = tipo
        stats = ESTADISTICAS_SOLDADO[tipo]
        self.radio = stats["radio"]
        self.vida_max = stats["vida"]
        self.vida = self.vida_max
        self.velocidad = stats["vel"]
        self.color = stats["color"]
        self.dano_enemigo_hits = stats["hits"]
        self.dano_base = stats["dano_base"]
        self.cooldown_max = stats["cooldown"]
        self.cooldown_ataque = 0
        self.punto_base = punto_base
        self.rango_deteccion = 700

    def recibir_dano(self, cantidad):
        self.vida -= cantidad
        return self.vida <= 0

    def actualizar(self, enemigos, bases):
        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        objetivo_enemigo = None
        mejor_d = None
        for en in enemigos:
            d = dist(self.x, self.y, en.x, en.y)
            if d <= self.rango_deteccion and (mejor_d is None or d < mejor_d):
                mejor_d = d
                objetivo_enemigo = en

        if objetivo_enemigo is not None:
            d = mejor_d
            alcance = self.radio + objetivo_enemigo.radio + 6
            if d > alcance:
                dx, dy = (objetivo_enemigo.x - self.x) / d, (objetivo_enemigo.y - self.y) / d
                self.x += dx * self.velocidad
                self.y += dy * self.velocidad
                return None
            elif self.cooldown_ataque <= 0:
                self.cooldown_ataque = self.cooldown_max
                return ("atacar_enemigo", objetivo_enemigo)
            return None

        bases_vivas = [b for b in bases if not b.destruido]
        if bases_vivas:
            objetivo_base = min(bases_vivas, key=lambda b: dist(self.x, self.y, b.x, b.y))
            d = dist(self.x, self.y, objetivo_base.x, objetivo_base.y)
            alcance = self.radio + 45
            if d > alcance:
                dx, dy = (objetivo_base.x - self.x) / d, (objetivo_base.y - self.y) / d
                self.x += dx * self.velocidad
                self.y += dy * self.velocidad
                return None
            elif self.cooldown_ataque <= 0:
                self.cooldown_ataque = self.cooldown_max
                return ("atacar_base", objetivo_base)
            return None

        d = dist(self.x, self.y, self.punto_base[0], self.punto_base[1])
        if d > 50:
            dx, dy = (self.punto_base[0] - self.x) / d, (self.punto_base[1] - self.y) / d
            self.x += dx * self.velocidad * 0.6
            self.y += dy * self.velocidad * 0.6
        return None

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        if -30 <= sx <= ANCHO + 30 and -30 <= sy <= ALTO + 30:
            pygame.draw.circle(superficie, self.color, (int(sx), int(sy)), self.radio)
            pygame.draw.circle(superficie, BLANCO, (int(sx), int(sy)), self.radio, 2)
            barra_ancho = self.radio * 2
            x0 = sx - self.radio
            y0 = sy - self.radio - 10
            pygame.draw.rect(superficie, (40, 40, 40), (x0, y0, barra_ancho, 4))
            pygame.draw.rect(superficie, VERDE, (x0, y0, barra_ancho * (self.vida / self.vida_max), 4))


# ----------------------------------------------------------------------
# PARTICULA
# ----------------------------------------------------------------------
class Particula:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        angulo = random.uniform(0, math.pi * 2)
        vel = random.uniform(2, 5)
        self.vx = math.cos(angulo) * vel
        self.vy = math.sin(angulo) * vel
        self.vida = random.randint(15, 28)
        self.color = color

    def actualizar(self):
        self.x += self.vx
        self.y += self.vy
        self.vida -= 1

    def dibujar(self, superficie, camara):
        if self.vida > 0:
            sx, sy = camara.aplicar(self.x, self.y)
            pygame.draw.circle(superficie, self.color, (int(sx), int(sy)), 3)


# ----------------------------------------------------------------------
# DECORACION (arboles / rocas, sin colision)
# ----------------------------------------------------------------------
def generar_decoracion(zonas_prohibidas, circulos_prohibidos=None):
    circulos_prohibidos = circulos_prohibidos or []
    decoracion = []
    intentos = 0
    while len(decoracion) < 160 and intentos < 3000:
        intentos += 1
        x = random.uniform(30, MUNDO_ANCHO - 30)
        y = random.uniform(30, MUNDO_ALTO - 30)
        if any(zona.collidepoint(x, y) for zona in zonas_prohibidas):
            continue
        if any(dist(x, y, cx, cy) < r for cx, cy, r in circulos_prohibidos):
            continue
        tipo = random.choice(["arbol", "arbol", "roca"])
        decoracion.append((tipo, x, y))
    return decoracion


def dibujar_decoracion(superficie, camara, decoracion):
    for tipo, x, y in decoracion:
        sx, sy = camara.aplicar(x, y)
        if -20 <= sx <= ANCHO + 20 and -20 <= sy <= ALTO + 20:
            if tipo == "arbol":
                pygame.draw.circle(superficie, MARRON_OSC, (int(sx), int(sy + 6)), 4)
                pygame.draw.circle(superficie, VERDE_OSCURO, (int(sx), int(sy - 6)), 14)
                pygame.draw.circle(superficie, VERDE, (int(sx - 4), int(sy - 10)), 10)
            else:
                pygame.draw.ellipse(superficie, GRIS, (sx - 10, sy - 6, 20, 12))
                pygame.draw.ellipse(superficie, GRIS_CLARO, (sx - 10, sy - 6, 20, 12), 1)


# ----------------------------------------------------------------------
# JUEGO
# ----------------------------------------------------------------------
class Juego:
    def __init__(self):
        self.reiniciar()

    def crear_poblado_principal(self):
        cx, cy = MUNDO_ANCHO / 2, MUNDO_ALTO / 2
        posiciones = [
            (cx - 160, cy - 100, 90, 70),
            (cx + 160, cy - 100, 90, 70),
            (cx - 160, cy + 110, 90, 70),
            (cx + 160, cy + 110, 90, 70),
            (cx, cy, 130, 100),
        ]
        casas = [Edificio(x, y, a, h, "Casa Principal" if a == 130 else "Casa")
                 for x, y, a, h in posiciones]
        cuartel = Cuartel(cx, cy + 190)
        return casas, cuartel, (cx, cy), "Poblado Principal"

    def crear_puesto_avanzado(self, cx, cy):
        casas = [
            Edificio(cx - 70, cy + 120, 80, 60, "Casa"),
            Edificio(cx + 70, cy + 120, 80, 60, "Casa"),
        ]
        cuartel = Cuartel(cx, cy - 150)
        return casas, cuartel, (cx, cy), "Puesto Avanzado"

    def crear_bases_enemigas(self):
        posiciones = [
            # esquinas
            (260, 260),
            (MUNDO_ANCHO - 260, 260),
            (260, MUNDO_ALTO - 260),
            (MUNDO_ANCHO - 260, MUNDO_ALTO - 260),
            # puntos medios de cada borde
            (MUNDO_ANCHO / 2, 200),
            (MUNDO_ANCHO / 2, MUNDO_ALTO - 200),
            (200, MUNDO_ALTO / 2),
            (MUNDO_ANCHO - 200, MUNDO_ALTO / 2 + 100),
        ]
        return [BaseEnemiga(x, y) for x, y in posiciones]

    def reiniciar(self):
        self.camara = Camara()

        casas1, cuartel1, centro1, nombre1 = self.crear_poblado_principal()
        casas2, cuartel2, centro2, nombre2 = self.crear_puesto_avanzado(1900, 700)
        self.edificios = casas1 + casas2
        self.cuarteles = [cuartel1, cuartel2]
        self.poblados = [
            {"centro": centro1, "nombre": nombre1},
            {"centro": centro2, "nombre": nombre2},
        ]

        self.torres = []
        self.mercados = []
        self.talleres = []
        self.bases_enemigas = self.crear_bases_enemigas()
        self.jugador = Jugador(centro1[0], centro1[1] - 220)
        self.max_soldados = 18

        # Muros iniciales: un anillo de defensa alrededor del poblado principal
        self.muros = []
        radio_muro = 300
        num_muros_iniciales = 16
        for i in range(num_muros_iniciales):
            angulo = 2 * math.pi * i / num_muros_iniciales
            mx_ = centro1[0] + math.cos(angulo) * radio_muro
            my_ = centro1[1] + math.sin(angulo) * radio_muro
            self.muros.append(Muro(mx_, my_))

        # Tropas iniciales: 10 soldados normales ya entrenados en el cuartel principal
        self.soldados = []
        for i in range(10):
            angulo = 2 * math.pi * i / 10
            ox = cuartel1.x + math.cos(angulo) * 55
            oy = cuartel1.y + math.sin(angulo) * 55
            self.soldados.append(Soldado(ox, oy, "normal", (cuartel1.x, cuartel1.y)))

        zona1 = pygame.Rect(int(centro1[0] - 340), int(centro1[1] - 340), 680, 680)
        zona2 = pygame.Rect(int(centro2[0] - 220), int(centro2[1] - 220), 440, 440)
        circulos = [(b.x, b.y, 120) for b in self.bases_enemigas]
        self.decoracion = generar_decoracion([zona1, zona2], circulos)

        self.proyectiles = []
        self.enemigos = []
        self.particulas = []
        self.oros = []
        self.puntaje = 0
        self.oleada = 1
        self.tiempo_juego = 0
        self.intervalo_oleada = 45 * FPS
        self.ingreso_pasivo = 0
        self.game_over = False
        self.victoria = False
        self.victoria_oleada_timer = 90
        self.mensaje_accion = ""
        self.mensaje_accion_timer = 0
        self.modo_construccion = False
        self.tipo_construccion = "torre"
        self.radio_construccion = 550
        self.panel_gestion = False

    def vida_poblado(self):
        return sum(e.vida for e in self.edificios), sum(e.vida_max for e in self.edificios)

    def poblado_destruido(self):
        return all(e.destruido for e in self.edificios)

    def estructuras_defendibles(self):
        return self.edificios + self.torres + self.muros + self.cuarteles + self.mercados + self.talleres

    def estructuras_activas(self):
        return [e for e in self.estructuras_defendibles() if not e.destruido]

    def estructuras_reparables_cercanas(self):
        candidatos = [e for e in self.estructuras_defendibles()
                      if (e.destruido or e.vida < e.vida_max)
                      and dist(self.jugador.x, self.jugador.y, e.x, e.y) < 90]
        if not candidatos:
            return None
        return min(candidatos, key=lambda e: dist(self.jugador.x, self.jugador.y, e.x, e.y))

    def edificio_mejorable_cercano(self):
        candidatos = [e for e in self.edificios
                      if not e.destruido and e.nivel < e.nivel_max
                      and dist(self.jugador.x, self.jugador.y, e.x, e.y) < 90]
        if not candidatos:
            return None
        return min(candidatos, key=lambda e: dist(self.jugador.x, self.jugador.y, e.x, e.y))

    def cuartel_cercano_activo(self):
        candidatos = [c for c in self.cuarteles
                      if not c.destruido and dist(self.jugador.x, self.jugador.y, c.x, c.y) < 110]
        return candidatos[0] if candidatos else None

    def poblado_mas_cercano(self, x, y):
        return min(self.poblados, key=lambda p: dist(x, y, p["centro"][0], p["centro"][1]))

    def costo_torre(self):
        return 80 + 35 * len(self.torres)

    def costo_muro(self):
        return 30 + 10 * len(self.muros)

    def costo_casa(self):
        return 80 + 18 * len(self.edificios)

    def costo_mercado(self):
        return 110 + 30 * len(self.mercados)

    def costo_taller(self):
        return 90 + 25 * len(self.talleres)

    def costo_por_tipo(self, tipo):
        return {
            "torre": self.costo_torre(),
            "muro": self.costo_muro(),
            "casa": self.costo_casa(),
            "mercado": self.costo_mercado(),
            "taller": self.costo_taller(),
        }[tipo]

    def validar_colocacion_construccion(self, tipo, x, y):
        centro = self.poblado_mas_cercano(x, y)["centro"]
        if dist(x, y, centro[0], centro[1]) > self.radio_construccion:
            return False, "Muy lejos de un poblado"
        sector_necesario = SECTOR_REQUERIDO.get(tipo)
        if sector_necesario is not None:
            sector_actual = obtener_sector(x - centro[0], y - centro[1])
            if sector_actual != sector_necesario:
                return False, f"Eso va en el sector {sector_necesario}"
        min_dist = {"torre": 75, "muro": 35, "casa": 70, "mercado": 65, "taller": 65}[tipo]
        for e in self.estructuras_defendibles():
            if dist(x, y, e.x, e.y) < min_dist:
                return False, "Muy cerca de otra estructura"
        costo = self.costo_por_tipo(tipo)
        if self.jugador.oro < costo:
            return False, "Oro insuficiente"
        return True, ""

    def alternar_modo_construccion(self, tipo):
        if self.modo_construccion and self.tipo_construccion == tipo:
            self.modo_construccion = False
        else:
            self.modo_construccion = True
            self.tipo_construccion = tipo

    def tipos_disponibles(self):
        pool = ["normal"]
        if self.oleada >= 2:
            pool += ["rapido", "rapido"]
        if self.oleada >= 3:
            pool += ["distancia"]
        if self.oleada >= 4:
            pool += ["tanque"]
        return pool

    def nueva_oleada(self):
        self.oleada += 1
        self.victoria_oleada_timer = 90

    def crear_particulas(self, x, y, color, cantidad=12):
        for _ in range(cantidad):
            self.particulas.append(Particula(x, y, color))

    def mostrar_mensaje(self, texto):
        self.mensaje_accion = texto
        self.mensaje_accion_timer = 90

    def actualizar(self, teclas, mouse_click, tecla_e, tecla_u, tecla_t, tecla_g,
                    tecla_c, tecla_m, tecla_k, tecla_1, tecla_2, tecla_3, tecla_p):
        if self.game_over:
            return

        dx = dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= 1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += 1
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy -= 1
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy += 1
        self.jugador.mover(dx, dy)

        mx, my = pygame.mouse.get_pos()
        mundo_mx, mundo_my = mx + self.camara.x, my + self.camara.y
        self.jugador.apuntar(mundo_mx, mundo_my)
        self.jugador.actualizar()

        if tecla_p:
            self.panel_gestion = not self.panel_gestion

        if tecla_t:
            self.alternar_modo_construccion("torre")
        if tecla_g:
            self.alternar_modo_construccion("muro")
        if tecla_c:
            self.alternar_modo_construccion("casa")
        if tecla_m:
            self.alternar_modo_construccion("mercado")
        if tecla_k:
            self.alternar_modo_construccion("taller")

        if self.modo_construccion:
            if mouse_click:
                valido, motivo = self.validar_colocacion_construccion(self.tipo_construccion, mundo_mx, mundo_my)
                if valido:
                    costo = self.costo_por_tipo(self.tipo_construccion)
                    self.jugador.oro -= costo
                    if self.tipo_construccion == "torre":
                        self.torres.append(Torre(mundo_mx, mundo_my))
                    elif self.tipo_construccion == "muro":
                        self.muros.append(Muro(mundo_mx, mundo_my))
                    elif self.tipo_construccion == "casa":
                        self.edificios.append(Edificio(mundo_mx, mundo_my, 80, 60, "Casa"))
                    elif self.tipo_construccion == "mercado":
                        self.mercados.append(Mercado(mundo_mx, mundo_my))
                    elif self.tipo_construccion == "taller":
                        self.talleres.append(Taller(mundo_mx, mundo_my))
                    nombre_tipo = NOMBRES_CONSTRUCCION[self.tipo_construccion]
                    self.mostrar_mensaje(f"{nombre_tipo} construido (-{costo} oro)")
                    self.modo_construccion = False
                else:
                    self.mostrar_mensaje(motivo)
        else:
            if (teclas[pygame.K_SPACE] or mouse_click) and self.jugador.puede_disparar():
                self.proyectiles.append(self.jugador.disparar())

        if self.mensaje_accion_timer > 0:
            self.mensaje_accion_timer -= 1

        if tecla_e:
            objetivo = self.estructuras_reparables_cercanas()
            if objetivo is not None:
                costo = objetivo.costo_reparacion()
                if self.jugador.oro >= costo:
                    self.jugador.oro -= costo
                    objetivo.reparar()
                    self.crear_particulas(objetivo.x, objetivo.y, VERDE, 18)
                    self.mostrar_mensaje(f"¡{objetivo.nombre} reparada! (-{costo} oro)")
                else:
                    self.mostrar_mensaje(f"Te faltan {costo - self.jugador.oro} de oro")

        if tecla_u:
            objetivo = self.edificio_mejorable_cercano()
            if objetivo is not None:
                costo = objetivo.costo_mejora()
                if costo is not None and self.jugador.oro >= costo:
                    self.jugador.oro -= costo
                    objetivo.mejorar()
                    self.crear_particulas(objetivo.x, objetivo.y, AMARILLO, 18)
                    self.mostrar_mensaje(f"¡{objetivo.nombre} mejorada a nivel {objetivo.nivel}!")
                elif costo is not None:
                    self.mostrar_mensaje(f"Te faltan {costo - self.jugador.oro} de oro")

        if tecla_1 or tecla_2 or tecla_3:
            cuartel = self.cuartel_cercano_activo()
            if cuartel is None:
                self.mostrar_mensaje("Acercate a un cuartel para entrenar tropas")
            elif len(self.soldados) >= self.max_soldados:
                self.mostrar_mensaje("Poblacion maxima de soldados alcanzada")
            else:
                tipo = "normal" if tecla_1 else ("rapido" if tecla_2 else "tanque")
                costo = ESTADISTICAS_SOLDADO[tipo]["costo"]
                if self.jugador.oro >= costo:
                    self.jugador.oro -= costo
                    ox = cuartel.x + random.uniform(-40, 40)
                    oy = cuartel.y + random.uniform(-40, 40)
                    self.soldados.append(Soldado(ox, oy, tipo, (cuartel.x, cuartel.y)))
                    self.mostrar_mensaje(f"Soldado {tipo} entrenado (-{costo} oro)")
                else:
                    self.mostrar_mensaje(f"Te faltan {costo - self.jugador.oro} de oro")

        self.camara.actualizar(self.jugador.x, self.jugador.y)

        # Progreso de oleadas (dificultad con el tiempo)
        self.tiempo_juego += 1
        if self.tiempo_juego % self.intervalo_oleada == 0:
            self.nueva_oleada()
        if self.victoria_oleada_timer > 0:
            self.victoria_oleada_timer -= 1

        # Ingreso pasivo de mercados y talleres
        if self.tiempo_juego % FPS == 0:
            ingreso = (sum(Mercado.INGRESO_POR_SEGUNDO for m in self.mercados if not m.destruido) +
                       sum(Taller.INGRESO_POR_SEGUNDO for t in self.talleres if not t.destruido))
            self.ingreso_pasivo = ingreso
            if ingreso > 0:
                self.jugador.oro += ingreso

        # Bases enemigas: generan tropas
        for base in self.bases_enemigas:
            if base.destruido:
                continue
            base.temporizador_spawn += 1
            intervalo = max(70, 300 - self.oleada * 12)
            if base.temporizador_spawn >= intervalo:
                base.temporizador_spawn = 0
                tipo = random.choice(self.tipos_disponibles())
                ex = base.x + random.uniform(-25, 25)
                ey = base.y + random.uniform(-25, 25)
                self.enemigos.append(Enemigo(ex, ey, self.oleada, tipo))

        # Torres: disparar
        for torre in self.torres:
            if torre.destruido:
                continue
            disparo = torre.actualizar(self.enemigos)
            if disparo is not None:
                self.proyectiles.append(disparo)

        # Proyectiles: mover y resolver impactos de balas enemigas
        for p in self.proyectiles[:]:
            p.actualizar()
            if p.fuera_de_rango():
                if p in self.proyectiles:
                    self.proyectiles.remove(p)
                continue
            if p.dueño == "enemigo":
                if dist(p.x, p.y, self.jugador.x, self.jugador.y) < self.jugador.radio:
                    self.jugador.recibir_dano(p.dano)
                    self.crear_particulas(p.x, p.y, ROJO, 6)
                    if p in self.proyectiles:
                        self.proyectiles.remove(p)
                    continue
                for ed in self.estructuras_defendibles():
                    if not ed.destruido and ed.rect.collidepoint(p.x, p.y):
                        ed.recibir_dano(p.dano)
                        self.crear_particulas(p.x, p.y, NARANJA, 6)
                        if p in self.proyectiles:
                            self.proyectiles.remove(p)
                        break

        # Balas del jugador/torres: contra enemigos y bases enemigas
        for p in self.proyectiles[:]:
            if p.dueño != "jugador":
                continue
            impactado = False
            for en in self.enemigos[:]:
                if dist(p.x, p.y, en.x, en.y) < en.radio:
                    if p in self.proyectiles:
                        self.proyectiles.remove(p)
                    impactado = True
                    if en.recibir_impacto():
                        self.crear_particulas(en.x, en.y, en.color)
                        self.enemigos.remove(en)
                        self.puntaje += 10 * self.oleada
                        valor_oro = random.randint(en.oro_min, en.oro_max)
                        self.oros.append(Oro(en.x, en.y, valor_oro))
                    break
            if impactado:
                continue
            for base in self.bases_enemigas:
                if not base.destruido and base.rect.collidepoint(p.x, p.y):
                    if p in self.proyectiles:
                        self.proyectiles.remove(p)
                    estaba_destruida = base.destruido
                    base.recibir_dano(4)
                    self.crear_particulas(p.x, p.y, ROJO_OSCURO, 6)
                    if not estaba_destruida and base.destruido:
                        self.jugador.oro += base.recompensa_oro
                        self.puntaje += base.recompensa_puntos
                        self.mostrar_mensaje(f"¡Base enemiga destruida! +{base.recompensa_oro} oro")
                    break

        # Enemigos: mover / atacar
        estructuras = self.estructuras_activas()
        for en in self.enemigos[:]:
            resultado = en.actualizar(estructuras, self.jugador)
            if resultado is not None:
                accion = resultado[0]
                if accion == "melee":
                    objetivo_atacado = resultado[1]
                    objetivo_atacado.recibir_dano(en.dano)
                    self.crear_particulas(en.x, en.y,
                                           NARANJA if isinstance(objetivo_atacado, Estructura) else ROJO, 8)
                elif accion == "disparo":
                    _, dx, dy = resultado
                    self.proyectiles.append(
                        Proyectil(en.x, en.y, dx * 7, dy * 7, "enemigo", en.dano))

        # Soldados aliados: mover / atacar
        for s in self.soldados[:]:
            resultado = s.actualizar(self.enemigos, self.bases_enemigas)
            if resultado is not None:
                accion, objetivo = resultado
                if accion == "atacar_enemigo":
                    en = objetivo
                    muerto = False
                    for _ in range(s.dano_enemigo_hits):
                        if en.recibir_impacto():
                            muerto = True
                            break
                    if muerto:
                        self.crear_particulas(en.x, en.y, en.color)
                        if en in self.enemigos:
                            self.enemigos.remove(en)
                        self.puntaje += 10 * self.oleada
                        valor_oro = random.randint(en.oro_min, en.oro_max)
                        self.oros.append(Oro(en.x, en.y, valor_oro))
                    else:
                        if en.tipo != "distancia":
                            s.recibir_dano(en.dano)
                        self.crear_particulas(en.x, en.y, BLANCO, 5)
                elif accion == "atacar_base":
                    base = objetivo
                    estaba_destruida = base.destruido
                    base.recibir_dano(s.dano_base)
                    self.crear_particulas(base.x, base.y, NARANJA, 6)
                    if not estaba_destruida and base.destruido:
                        self.jugador.oro += base.recompensa_oro
                        self.puntaje += base.recompensa_puntos
                        self.mostrar_mensaje(f"¡Base enemiga destruida! +{base.recompensa_oro} oro")
            if s.vida <= 0:
                self.crear_particulas(s.x, s.y, s.color, 10)
                self.soldados.remove(s)

        # Oro: recoleccion
        for oro in self.oros[:]:
            oro.actualizar()
            if dist(oro.x, oro.y, self.jugador.x, self.jugador.y) < self.jugador.radio + oro.radio + 8:
                self.jugador.oro += oro.valor
                self.oros.remove(oro)

        for part in self.particulas[:]:
            part.actualizar()
            if part.vida <= 0:
                self.particulas.remove(part)

        if self.poblado_destruido() or self.jugador.vida <= 0:
            self.game_over = True
        elif all(b.destruido for b in self.bases_enemigas):
            self.game_over = True
            self.victoria = True

    # ------------------------------------------------------------------
    def dibujar_suelo(self, superficie):
        superficie.fill(VERDE_PASTO)
        tam_celda = 64
        inicio_x = -int(self.camara.x) % tam_celda - tam_celda
        inicio_y = -int(self.camara.y) % tam_celda - tam_celda
        col = 0
        x = inicio_x
        while x < ANCHO + tam_celda:
            fila = 0
            y = inicio_y
            while y < ALTO + tam_celda:
                if (col + fila) % 2 == 0:
                    pygame.draw.rect(superficie, VERDE_PASTO2, (x, y, tam_celda, tam_celda))
                y += tam_celda
                fila += 1
            x += tam_celda
            col += 1

        bx, by = self.camara.aplicar(0, 0)
        pygame.draw.rect(superficie, (20, 20, 20), (bx, by, MUNDO_ANCHO, MUNDO_ALTO), 4)

    def dibujar_minimapa(self, superficie):
        mm_ancho, mm_alto = 170, 130
        mm_x, mm_y = ANCHO - mm_ancho - 15, 15
        escala_x = mm_ancho / MUNDO_ANCHO
        escala_y = mm_alto / MUNDO_ALTO

        fondo = pygame.Surface((mm_ancho, mm_alto), pygame.SRCALPHA)
        fondo.fill((0, 0, 0, 150))
        superficie.blit(fondo, (mm_x, mm_y))
        pygame.draw.rect(superficie, BLANCO, (mm_x, mm_y, mm_ancho, mm_alto), 2)

        for ed in self.edificios + self.cuarteles:
            color = GRIS if ed.destruido else VERDE
            px = mm_x + ed.x * escala_x
            py = mm_y + ed.y * escala_y
            pygame.draw.circle(superficie, color, (int(px), int(py)), 4)

        for torre in self.torres:
            color = GRIS if torre.destruido else AZUL
            px = mm_x + torre.x * escala_x
            py = mm_y + torre.y * escala_y
            pygame.draw.circle(superficie, color, (int(px), int(py)), 3)

        for muro in self.muros:
            color = GRIS if muro.destruido else GRIS_CLARO
            px = mm_x + muro.x * escala_x
            py = mm_y + muro.y * escala_y
            pygame.draw.circle(superficie, color, (int(px), int(py)), 2)

        for m in self.mercados + self.talleres:
            color = GRIS if m.destruido else ORO_COLOR
            px = mm_x + m.x * escala_x
            py = mm_y + m.y * escala_y
            pygame.draw.circle(superficie, color, (int(px), int(py)), 3)

        for base in self.bases_enemigas:
            color = GRIS if base.destruido else ROJO_OSCURO
            px = mm_x + base.x * escala_x
            py = mm_y + base.y * escala_y
            pygame.draw.circle(superficie, color, (int(px), int(py)), 5)

        for en in self.enemigos:
            px = mm_x + en.x * escala_x
            py = mm_y + en.y * escala_y
            pygame.draw.circle(superficie, ROJO, (int(px), int(py)), 2)

        for s in self.soldados:
            px = mm_x + s.x * escala_x
            py = mm_y + s.y * escala_y
            pygame.draw.circle(superficie, AZUL, (int(px), int(py)), 2)

        jx = mm_x + self.jugador.x * escala_x
        jy = mm_y + self.jugador.y * escala_y
        pygame.draw.circle(superficie, AMARILLO, (int(jx), int(jy)), 4)

        cam_rect = pygame.Rect(
            mm_x + self.camara.x * escala_x, mm_y + self.camara.y * escala_y,
            ANCHO * escala_x, ALTO * escala_y
        )
        pygame.draw.rect(superficie, AMARILLO, cam_rect, 1)

    def dibujar_hud(self, superficie):
        texto = fuente_chica.render("Tu vida", True, BLANCO)
        superficie.blit(texto, (15, 15))
        pygame.draw.rect(superficie, (40, 40, 40), (15, 36, 180, 16))
        prop = self.jugador.vida / self.jugador.vida_max
        color = VERDE if prop > 0.5 else (NARANJA if prop > 0.25 else ROJO)
        pygame.draw.rect(superficie, color, (15, 36, 180 * prop, 16))
        pygame.draw.rect(superficie, BLANCO, (15, 36, 180, 16), 1)

        vida_p, vida_p_max = self.vida_poblado()
        texto2 = fuente_chica.render("Poblados", True, BLANCO)
        superficie.blit(texto2, (15, 62))
        pygame.draw.rect(superficie, (40, 40, 40), (15, 83, 180, 16))
        prop2 = vida_p / vida_p_max if vida_p_max else 0
        color2 = VERDE if prop2 > 0.5 else (NARANJA if prop2 > 0.25 else ROJO)
        pygame.draw.rect(superficie, color2, (15, 83, 180 * prop2, 16))
        pygame.draw.rect(superficie, BLANCO, (15, 83, 180, 16), 1)

        texto_oro = fuente_media.render(f"Oro: {self.jugador.oro}", True, ORO_COLOR)
        superficie.blit(texto_oro, (15, 108))
        if self.ingreso_pasivo > 0:
            texto_ingreso = fuente_mini.render(f"+{self.ingreso_pasivo}/seg pasivo", True, GRIS_CLARO)
            superficie.blit(texto_ingreso, (140, 114))

        texto_puntaje = fuente_media.render(f"Puntaje: {self.puntaje}", True, BLANCO)
        superficie.blit(texto_puntaje, (15, 138))

        texto_oleada = fuente_media.render(f"Oleada: {self.oleada}", True, BLANCO)
        superficie.blit(texto_oleada, (15, 168))

        bases_destruidas = sum(1 for b in self.bases_enemigas if b.destruido)
        texto_bases = fuente_chica.render(
            f"Bases enemigas: {bases_destruidas}/{len(self.bases_enemigas)} destruidas", True, GRIS_CLARO)
        superficie.blit(texto_bases, (15, 198))

        texto_soldados = fuente_chica.render(
            f"Soldados: {len(self.soldados)}/{self.max_soldados}", True, GRIS_CLARO)
        superficie.blit(texto_soldados, (15, 222))

        ayuda1 = fuente_mini.render("E reparar | U mejorar | T torre | G muro | C casa", True, GRIS_CLARO)
        superficie.blit(ayuda1, (15, ALTO - 46))
        ayuda2 = fuente_mini.render("M mercado | K taller | 1/2/3 soldados | P gestion", True, GRIS_CLARO)
        superficie.blit(ayuda2, (15, ALTO - 26))

        if self.victoria_oleada_timer > 0 and self.oleada > 1:
            aviso = fuente_grande.render(f"OLEADA {self.oleada}", True, AMARILLO)
            superficie.blit(aviso, (ANCHO // 2 - aviso.get_width() // 2, 40))

        if not self.modo_construccion:
            objetivo = self.estructuras_reparables_cercanas()
            if objetivo is not None and not self.game_over:
                costo = objetivo.costo_reparacion()
                sx, sy = self.camara.aplicar(objetivo.x, objetivo.y)
                texto_e = fuente_mini.render(f"E: reparar ({costo} oro)", True,
                                              BLANCO if self.jugador.oro >= costo else GRIS_CLARO)
                superficie.blit(texto_e, (sx - texto_e.get_width() // 2, sy - 70))

            mejorable = self.edificio_mejorable_cercano()
            if mejorable is not None and not self.game_over:
                costo_m = mejorable.costo_mejora()
                sx, sy = self.camara.aplicar(mejorable.x, mejorable.y)
                texto_u = fuente_mini.render(f"U: mejorar ({costo_m} oro)", True,
                                              AMARILLO if self.jugador.oro >= costo_m else GRIS_CLARO)
                superficie.blit(texto_u, (sx - texto_u.get_width() // 2, sy - 88))

            cuartel_cerca = self.cuartel_cercano_activo()
            if cuartel_cerca is not None and not self.game_over:
                sx, sy = self.camara.aplicar(cuartel_cerca.x, cuartel_cerca.y)
                linea = fuente_mini.render("1: Normal  2: Rapido  3: Tanque", True, BLANCO)
                superficie.blit(linea, (sx - linea.get_width() // 2, sy - 92))
        else:
            costo = self.costo_por_tipo(self.tipo_construccion)
            etiqueta = NOMBRES_CONSTRUCCION[self.tipo_construccion]
            sector_txt = SECTOR_REQUERIDO.get(self.tipo_construccion, "cualquiera")
            aviso_modo = fuente_chica.render(
                f"Modo construccion ({etiqueta}, sector {sector_txt}): clic para colocar "
                f"(costo: {costo} oro)", True, AMARILLO)
            superficie.blit(aviso_modo, (ANCHO // 2 - aviso_modo.get_width() // 2, ALTO - 55))

        if self.mensaje_accion_timer > 0:
            aviso = fuente_chica.render(self.mensaje_accion, True, AMARILLO)
            superficie.blit(aviso, (ANCHO // 2 - aviso.get_width() // 2, ALTO - 80))

        self.dibujar_minimapa(superficie)

        if self.panel_gestion:
            self.dibujar_panel_gestion(superficie)

    def dibujar_panel_gestion(self, superficie):
        ancho_panel, alto_panel = 360, 330
        x0 = ANCHO // 2 - ancho_panel // 2
        y0 = ALTO // 2 - alto_panel // 2
        capa = pygame.Surface((ancho_panel, alto_panel), pygame.SRCALPHA)
        capa.fill((10, 10, 20, 225))
        superficie.blit(capa, (x0, y0))
        pygame.draw.rect(superficie, BLANCO, (x0, y0, ancho_panel, alto_panel), 2)

        titulo = fuente_media.render("Gestion del Poblado", True, AMARILLO)
        superficie.blit(titulo, (x0 + ancho_panel // 2 - titulo.get_width() // 2, y0 + 12))

        casas_vivas = sum(1 for e in self.edificios if not e.destruido)
        torres_vivas = sum(1 for t in self.torres if not t.destruido)
        muros_vivos = sum(1 for m in self.muros if not m.destruido)
        mercados_vivos = sum(1 for m in self.mercados if not m.destruido)
        talleres_vivos = sum(1 for t in self.talleres if not t.destruido)
        cuarteles_vivos = sum(1 for c in self.cuarteles if not c.destruido)
        bases_destruidas = sum(1 for b in self.bases_enemigas if b.destruido)
        nombres_poblados = ", ".join(p["nombre"] for p in self.poblados)

        lineas = [
            f"Poblados: {nombres_poblados}",
            f"Casas en pie: {casas_vivas}/{len(self.edificios)}",
            f"Cuarteles en pie: {cuarteles_vivos}/{len(self.cuarteles)}",
            f"Torres activas: {torres_vivas}/{len(self.torres)}",
            f"Muros en pie: {muros_vivos}/{len(self.muros)}",
            f"Mercados: {mercados_vivos}/{len(self.mercados)}   "
            f"Talleres: {talleres_vivos}/{len(self.talleres)}",
            f"Soldados: {len(self.soldados)}/{self.max_soldados}",
            f"Bases enemigas destruidas: {bases_destruidas}/{len(self.bases_enemigas)}",
            f"Oro: {self.jugador.oro}  (+{self.ingreso_pasivo}/seg)   Puntaje: {self.puntaje}",
            f"Oleada actual: {self.oleada}",
        ]
        y = y0 + 55
        for linea in lineas:
            t = fuente_chica.render(linea, True, BLANCO)
            superficie.blit(t, (x0 + 16, y))
            y += 27

        cierre = fuente_mini.render("P para cerrar", True, GRIS_CLARO)
        superficie.blit(cierre, (x0 + ancho_panel // 2 - cierre.get_width() // 2, y0 + alto_panel - 24))

    def dibujar_preview_construccion(self, superficie):
        if not self.modo_construccion:
            return
        mx, my = pygame.mouse.get_pos()
        mundo_mx, mundo_my = mx + self.camara.x, my + self.camara.y
        centro = self.poblado_mas_cercano(mundo_mx, mundo_my)["centro"]
        valido, _ = self.validar_colocacion_construccion(self.tipo_construccion, mundo_mx, mundo_my)
        color = (60, 220, 100, 90) if valido else (220, 60, 60, 90)
        capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        radio_preview = 30 if self.tipo_construccion == "muro" else 40
        pygame.draw.circle(capa, color, (mx, my), radio_preview)
        pygame.draw.circle(capa, (255, 255, 255, 160), (mx, my), radio_preview, 2)
        superficie.blit(capa, (0, 0))

        cx_s, cy_s = self.camara.aplicar(*centro)
        pygame.draw.circle(superficie, (255, 255, 255), (int(cx_s), int(cy_s)), self.radio_construccion, 1)

        if SECTOR_REQUERIDO.get(self.tipo_construccion) is not None:
            for ang_grados in (-135, -45, 45, 135):
                rad = math.radians(ang_grados)
                ex = cx_s + math.cos(rad) * self.radio_construccion
                ey = cy_s + math.sin(rad) * self.radio_construccion
                pygame.draw.line(superficie, (255, 255, 255), (int(cx_s), int(cy_s)), (int(ex), int(ey)), 1)
            etiquetas = [(-90, "Militar"), (0, "Comercial"), (90, "Civil"), (180, "Trabajo")]
            for ang_grados, nombre in etiquetas:
                rad = math.radians(ang_grados)
                lx = cx_s + math.cos(rad) * self.radio_construccion * 0.55
                ly = cy_s + math.sin(rad) * self.radio_construccion * 0.55
                texto = fuente_mini.render(nombre, True, SECTOR_COLOR[nombre])
                superficie.blit(texto, (lx - texto.get_width() // 2, ly - texto.get_height() // 2))

    def dibujar(self, superficie):
        self.dibujar_suelo(superficie)
        dibujar_decoracion(superficie, self.camara, self.decoracion)
        for base in self.bases_enemigas:
            base.dibujar(superficie, self.camara)
        for ed in self.edificios:
            ed.dibujar(superficie, self.camara)
        for cuartel in self.cuarteles:
            cuartel.dibujar(superficie, self.camara)
        for m in self.mercados:
            m.dibujar(superficie, self.camara)
        for t in self.talleres:
            t.dibujar(superficie, self.camara)
        for muro in self.muros:
            muro.dibujar(superficie, self.camara)
        for torre in self.torres:
            torre.dibujar(superficie, self.camara)
        for oro in self.oros:
            oro.dibujar(superficie, self.camara)
        for en in self.enemigos:
            en.dibujar(superficie, self.camara)
        for s in self.soldados:
            s.dibujar(superficie, self.camara)
        for p in self.proyectiles:
            p.dibujar(superficie, self.camara)
        self.jugador.dibujar(superficie, self.camara)
        for part in self.particulas:
            part.dibujar(superficie, self.camara)
        self.dibujar_preview_construccion(superficie)
        self.dibujar_hud(superficie)

        if self.game_over:
            overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            superficie.blit(overlay, (0, 0))

            if self.victoria:
                titulo = "¡VICTORIA! BASES ENEMIGAS DESTRUIDAS"
                color_titulo = VERDE
            elif self.poblado_destruido():
                titulo = "¡TUS POBLADOS FUERON DESTRUIDOS!"
                color_titulo = ROJO
            else:
                titulo = "HAS CAIDO"
                color_titulo = ROJO
            texto1 = fuente_grande.render(titulo, True, color_titulo)
            texto2 = fuente_media.render(
                f"Puntaje final: {self.puntaje}  |  Llegaste a la oleada {self.oleada}", True, BLANCO)
            texto3 = fuente_chica.render("Presiona R para reiniciar o ESC para salir", True, GRIS_CLARO)

            superficie.blit(texto1, (ANCHO // 2 - texto1.get_width() // 2, ALTO // 2 - 80))
            superficie.blit(texto2, (ANCHO // 2 - texto2.get_width() // 2, ALTO // 2 - 20))
            superficie.blit(texto3, (ANCHO // 2 - texto3.get_width() // 2, ALTO // 2 + 30))


# ----------------------------------------------------------------------
# MENU DE INICIO
# ----------------------------------------------------------------------
def dibujar_menu(superficie, fase):
    superficie.fill((18, 28, 20))
    tam_celda = 64
    for x in range(0, ANCHO + tam_celda, tam_celda):
        for y in range(0, ALTO + tam_celda, tam_celda):
            if ((x // tam_celda) + (y // tam_celda)) % 2 == 0:
                pygame.draw.rect(superficie, (22, 36, 26), (x, y, tam_celda, tam_celda))

    titulo = fuente_titulo.render("DEFENSA DE BASE", True, AMARILLO)
    subtitulo = fuente_media.render("Mundo Abierto", True, BLANCO)
    superficie.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 40))
    superficie.blit(subtitulo, (ANCHO // 2 - subtitulo.get_width() // 2, 96))

    lineas = [
        "Proteje tus poblados de las bases enemigas del mapa",
        "",
        "WASD/Flechas: moverte   Mouse: apuntar   Clic/ESPACIO: disparar",
        "E: reparar   U: mejorar casa",
        "T: torre (Militar)   G: muro   C: casa (Civil)",
        "M: mercado (Comercial)   K: taller (Trabajo)",
        "1/2/3: entrenar soldados en un cuartel",
        "P: panel de gestion del poblado",
    ]
    y = 165
    for i, linea in enumerate(lineas):
        color = BLANCO if i == 0 else GRIS_CLARO
        texto = fuente_chica.render(linea, True, color)
        superficie.blit(texto, (ANCHO // 2 - texto.get_width() // 2, y))
        y += 28

    if (fase // 30) % 2 == 0:
        cta = fuente_media.render("Presiona ENTER o hace clic para jugar", True, VERDE)
        superficie.blit(cta, (ANCHO // 2 - cta.get_width() // 2, ALTO - 66))

    salir = fuente_chica.render("ESC para salir", True, GRIS)
    superficie.blit(salir, (ANCHO // 2 - salir.get_width() // 2, ALTO - 32))


# ----------------------------------------------------------------------
# BUCLE PRINCIPAL
# ----------------------------------------------------------------------
def main():
    estado = "menu"
    juego = None
    fase_menu = 0
    ejecutando = True

    while ejecutando:
        mouse_click = False
        tecla_e = tecla_u = tecla_t = tecla_g = False
        tecla_c = tecla_m = tecla_k = False
        tecla_1 = tecla_2 = tecla_3 = tecla_p = False
        iniciar = False

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    ejecutando = False
                elif estado == "menu" and evento.key == pygame.K_RETURN:
                    iniciar = True
                elif estado == "jugando":
                    if evento.key == pygame.K_r and juego.game_over:
                        juego.reiniciar()
                    elif evento.key == pygame.K_e:
                        tecla_e = True
                    elif evento.key == pygame.K_u:
                        tecla_u = True
                    elif evento.key == pygame.K_t:
                        tecla_t = True
                    elif evento.key == pygame.K_g:
                        tecla_g = True
                    elif evento.key == pygame.K_c:
                        tecla_c = True
                    elif evento.key == pygame.K_m:
                        tecla_m = True
                    elif evento.key == pygame.K_k:
                        tecla_k = True
                    elif evento.key == pygame.K_1:
                        tecla_1 = True
                    elif evento.key == pygame.K_2:
                        tecla_2 = True
                    elif evento.key == pygame.K_3:
                        tecla_3 = True
                    elif evento.key == pygame.K_p:
                        tecla_p = True
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if estado == "menu":
                    iniciar = True
                else:
                    mouse_click = True

        if estado == "menu":
            fase_menu += 1
            if iniciar:
                juego = Juego()
                estado = "jugando"
            dibujar_menu(pantalla, fase_menu)
        else:
            teclas = pygame.key.get_pressed()
            juego.actualizar(teclas, mouse_click, tecla_e, tecla_u, tecla_t, tecla_g,
                              tecla_c, tecla_m, tecla_k, tecla_1, tecla_2, tecla_3, tecla_p)
            juego.dibujar(pantalla)

        pygame.display.flip()
        reloj.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()