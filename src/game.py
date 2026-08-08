"""
DEFENSA DE BASE - MUNDO ABIERTO
================================
Controlas a un soldado que se mueve libremente por un mapa grande
para proteger un POBLADO (varios edificios) de oleadas de enemigos
que aparecen desde los bordes del mapa y avanzan hacia las casas.

Caracteristicas:
  - 4 tipos de enemigos: normal, rapido, tanque y a distancia.
  - Sistema de oro: los enemigos sueltan monedas al morir.
  - Reparar y MEJORAR las casas del poblado (mas vida maxima).
  - Construir TORRES DE DEFENSA que disparan solas a los enemigos.
  - Menu de inicio.

Controles:
  - W A S D o FLECHAS: mover al personaje
  - MOUSE: apuntar
  - CLIC IZQUIERDO o ESPACIO: disparar
  - E: reparar / reconstruir la casa o torre mas cercana
  - U: mejorar la casa mas cercana (mas vida maxima)
  - T: activar/desactivar modo construccion de torre (clic para colocarla)
  - R: reiniciar cuando pierdas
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

fuente_titulo = pygame.font.SysFont("arial", 64, bold=True)
fuente_grande = pygame.font.SysFont("arial", 46, bold=True)
fuente_media  = pygame.font.SysFont("arial", 26, bold=True)
fuente_chica  = pygame.font.SysFont("arial", 18)
fuente_mini   = pygame.font.SysFont("arial", 15, bold=True)


def dist(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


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
        self.oro = 60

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
# PROYECTIL (compartido entre jugador/torres y enemigos a distancia)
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
# ESTRUCTURA BASE (casas y torres heredan de aca)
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
# EDIFICIO (casa del poblado, mejorable)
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

        # estrellas de nivel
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
# TORRE DE DEFENSA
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
def generar_decoracion(zona_prohibida):
    decoracion = []
    intentos = 0
    while len(decoracion) < 140 and intentos < 2000:
        intentos += 1
        x = random.uniform(30, MUNDO_ANCHO - 30)
        y = random.uniform(30, MUNDO_ALTO - 30)
        if zona_prohibida.collidepoint(x, y):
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

    def crear_poblado(self):
        cx, cy = MUNDO_ANCHO / 2, MUNDO_ALTO / 2
        posiciones = [
            (cx - 160, cy - 100, 90, 70),
            (cx + 160, cy - 100, 90, 70),
            (cx - 160, cy + 110, 90, 70),
            (cx + 160, cy + 110, 90, 70),
            (cx, cy, 130, 100),
        ]
        edificios = [Edificio(x, y, a, h, "Casa Principal" if a == 130 else "Casa")
                     for x, y, a, h in posiciones]
        return edificios, (cx, cy)

    def reiniciar(self):
        self.camara = Camara()
        self.edificios, self.centro_poblado = self.crear_poblado()
        self.torres = []
        cx, cy = self.centro_poblado
        self.jugador = Jugador(cx, cy - 220)

        zona_poblado = pygame.Rect(int(cx - 320), int(cy - 260), 640, 520)
        self.decoracion = generar_decoracion(zona_poblado)

        self.proyectiles = []
        self.enemigos = []
        self.particulas = []
        self.oros = []
        self.puntaje = 0
        self.oleada = 1
        self.enemigos_por_oleada = 8
        self.enemigos_restantes_oleada = self.enemigos_por_oleada
        self.temporizador_spawn = 0
        self.intervalo_spawn = 45
        self.game_over = False
        self.victoria_oleada_timer = 90
        self.mensaje_accion = ""
        self.mensaje_accion_timer = 0
        self.modo_construccion = False
        self.radio_construccion = 550

    def vida_poblado(self):
        return sum(e.vida for e in self.edificios), sum(e.vida_max for e in self.edificios)

    def poblado_destruido(self):
        return all(e.destruido for e in self.edificios)

    def estructuras_activas(self):
        return [e for e in (self.edificios + self.torres) if not e.destruido]

    def estructuras_reparables_cercanas(self):
        candidatos = [e for e in (self.edificios + self.torres)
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

    def costo_torre(self):
        return 80 + 35 * len(self.torres)

    def validar_colocacion_torre(self, x, y):
        if dist(x, y, self.centro_poblado[0], self.centro_poblado[1]) > self.radio_construccion:
            return False, "Muy lejos del poblado"
        for e in self.edificios + self.torres:
            if dist(x, y, e.x, e.y) < 75:
                return False, "Muy cerca de otra estructura"
        if self.jugador.oro < self.costo_torre():
            return False, "Oro insuficiente"
        return True, ""

    def punto_spawn_borde(self):
        lado = random.choice(["arriba", "abajo", "izq", "der"])
        if lado == "arriba":
            return random.uniform(0, MUNDO_ANCHO), -20
        if lado == "abajo":
            return random.uniform(0, MUNDO_ANCHO), MUNDO_ALTO + 20
        if lado == "izq":
            return -20, random.uniform(0, MUNDO_ALTO)
        return MUNDO_ANCHO + 20, random.uniform(0, MUNDO_ALTO)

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
        self.enemigos_por_oleada += 3
        self.enemigos_restantes_oleada = self.enemigos_por_oleada
        self.intervalo_spawn = max(15, self.intervalo_spawn - 2)
        self.victoria_oleada_timer = 90

    def crear_particulas(self, x, y, color, cantidad=12):
        for _ in range(cantidad):
            self.particulas.append(Particula(x, y, color))

    def mostrar_mensaje(self, texto):
        self.mensaje_accion = texto
        self.mensaje_accion_timer = 90

    def actualizar(self, teclas, mouse_click, tecla_e, tecla_u, tecla_t):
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

        if tecla_t:
            self.modo_construccion = not self.modo_construccion

        if self.modo_construccion:
            if mouse_click:
                valido, motivo = self.validar_colocacion_torre(mundo_mx, mundo_my)
                if valido:
                    costo = self.costo_torre()
                    self.jugador.oro -= costo
                    self.torres.append(Torre(mundo_mx, mundo_my))
                    self.mostrar_mensaje(f"Torre construida (-{costo} oro)")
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

        self.camara.actualizar(self.jugador.x, self.jugador.y)

        if self.enemigos_restantes_oleada > 0:
            self.temporizador_spawn += 1
            if self.temporizador_spawn >= self.intervalo_spawn:
                self.temporizador_spawn = 0
                ex, ey = self.punto_spawn_borde()
                tipo = random.choice(self.tipos_disponibles())
                self.enemigos.append(Enemigo(ex, ey, self.oleada, tipo))
                self.enemigos_restantes_oleada -= 1
        elif len(self.enemigos) == 0:
            self.nueva_oleada()

        if self.victoria_oleada_timer > 0:
            self.victoria_oleada_timer -= 1

        # Torres: disparar
        for torre in self.torres:
            if torre.destruido:
                continue
            disparo = torre.actualizar(self.enemigos)
            if disparo is not None:
                self.proyectiles.append(disparo)

        # Proyectiles
        for p in self.proyectiles[:]:
            p.actualizar()
            if p.fuera_de_rango():
                self.proyectiles.remove(p)
                continue
            if p.dueño == "enemigo":
                if dist(p.x, p.y, self.jugador.x, self.jugador.y) < self.jugador.radio:
                    self.jugador.recibir_dano(p.dano)
                    self.crear_particulas(p.x, p.y, ROJO, 6)
                    if p in self.proyectiles:
                        self.proyectiles.remove(p)
                    continue
                for ed in self.edificios + self.torres:
                    if not ed.destruido and ed.rect.collidepoint(p.x, p.y):
                        ed.recibir_dano(p.dano)
                        self.crear_particulas(p.x, p.y, NARANJA, 6)
                        if p in self.proyectiles:
                            self.proyectiles.remove(p)
                        break

        # Enemigos: mover / atacar
        estructuras = self.estructuras_activas()
        for en in self.enemigos[:]:
            resultado = en.actualizar(estructuras, self.jugador)
            if resultado is not None:
                accion = resultado[0]
                if accion == "melee":
                    objetivo_atacado = resultado[1]
                    if isinstance(objetivo_atacado, Estructura):
                        objetivo_atacado.recibir_dano(en.dano)
                        self.crear_particulas(en.x, en.y, NARANJA, 8)
                    else:
                        objetivo_atacado.recibir_dano(en.dano)
                        self.crear_particulas(en.x, en.y, ROJO, 8)
                elif accion == "disparo":
                    _, dx, dy = resultado
                    self.proyectiles.append(
                        Proyectil(en.x, en.y, dx * 7, dy * 7, "enemigo", en.dano))

        # Colisiones proyectil del jugador/torres con enemigos
        for p in self.proyectiles[:]:
            if p.dueño != "jugador":
                continue
            for en in self.enemigos[:]:
                if dist(p.x, p.y, en.x, en.y) < en.radio:
                    if p in self.proyectiles:
                        self.proyectiles.remove(p)
                    if en.recibir_impacto():
                        self.crear_particulas(en.x, en.y, en.color)
                        self.enemigos.remove(en)
                        self.puntaje += 10 * self.oleada
                        valor_oro = random.randint(en.oro_min, en.oro_max)
                        self.oros.append(Oro(en.x, en.y, valor_oro))
                    break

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

        for ed in self.edificios:
            color = GRIS if ed.destruido else VERDE
            px = mm_x + ed.x * escala_x
            py = mm_y + ed.y * escala_y
            pygame.draw.circle(superficie, color, (int(px), int(py)), 4)

        for torre in self.torres:
            color = GRIS if torre.destruido else AZUL
            px = mm_x + torre.x * escala_x
            py = mm_y + torre.y * escala_y
            pygame.draw.circle(superficie, color, (int(px), int(py)), 3)

        for en in self.enemigos:
            px = mm_x + en.x * escala_x
            py = mm_y + en.y * escala_y
            pygame.draw.circle(superficie, ROJO, (int(px), int(py)), 2)

        jx = mm_x + self.jugador.x * escala_x
        jy = mm_y + self.jugador.y * escala_y
        pygame.draw.circle(superficie, AZUL, (int(jx), int(jy)), 4)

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
        texto2 = fuente_chica.render("Poblado", True, BLANCO)
        superficie.blit(texto2, (15, 62))
        pygame.draw.rect(superficie, (40, 40, 40), (15, 83, 180, 16))
        prop2 = vida_p / vida_p_max if vida_p_max else 0
        color2 = VERDE if prop2 > 0.5 else (NARANJA if prop2 > 0.25 else ROJO)
        pygame.draw.rect(superficie, color2, (15, 83, 180 * prop2, 16))
        pygame.draw.rect(superficie, BLANCO, (15, 83, 180, 16), 1)

        texto_oro = fuente_media.render(f"Oro: {self.jugador.oro}", True, ORO_COLOR)
        superficie.blit(texto_oro, (15, 108))

        texto_puntaje = fuente_media.render(f"Puntaje: {self.puntaje}", True, BLANCO)
        superficie.blit(texto_puntaje, (15, 138))

        texto_oleada = fuente_media.render(f"Oleada: {self.oleada}", True, BLANCO)
        superficie.blit(texto_oleada, (15, 168))

        ayuda = fuente_mini.render("E reparar | U mejorar | T construir torre", True, GRIS_CLARO)
        superficie.blit(ayuda, (15, ALTO - 26))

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
        else:
            aviso_modo = fuente_chica.render(
                f"Modo construccion: clic para colocar torre (costo: {self.costo_torre()} oro) | T para cancelar",
                True, AMARILLO)
            superficie.blit(aviso_modo, (ANCHO // 2 - aviso_modo.get_width() // 2, ALTO - 55))

        if self.mensaje_accion_timer > 0:
            aviso = fuente_chica.render(self.mensaje_accion, True, AMARILLO)
            superficie.blit(aviso, (ANCHO // 2 - aviso.get_width() // 2, ALTO - 80))

        self.dibujar_minimapa(superficie)

    def dibujar_preview_construccion(self, superficie):
        if not self.modo_construccion:
            return
        mx, my = pygame.mouse.get_pos()
        mundo_mx, mundo_my = mx + self.camara.x, my + self.camara.y
        valido, _ = self.validar_colocacion_torre(mundo_mx, mundo_my)
        color = (60, 220, 100, 90) if valido else (220, 60, 60, 90)
        capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        pygame.draw.circle(capa, color, (mx, my), 40)
        pygame.draw.circle(capa, (255, 255, 255, 160), (mx, my), 40, 2)
        superficie.blit(capa, (0, 0))
        # rango de construccion permitido alrededor del poblado
        cx, cy = self.camara.aplicar(*self.centro_poblado)
        pygame.draw.circle(superficie, (255, 255, 255), (int(cx), int(cy)), self.radio_construccion, 1)

    def dibujar(self, superficie):
        self.dibujar_suelo(superficie)
        dibujar_decoracion(superficie, self.camara, self.decoracion)
        for ed in self.edificios:
            ed.dibujar(superficie, self.camara)
        for torre in self.torres:
            torre.dibujar(superficie, self.camara)
        for oro in self.oros:
            oro.dibujar(superficie, self.camara)
        for en in self.enemigos:
            en.dibujar(superficie, self.camara)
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

            if self.poblado_destruido():
                titulo = "¡POBLADO DESTRUIDO!"
            else:
                titulo = "HAS CAIDO"
            texto1 = fuente_grande.render(titulo, True, ROJO)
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
    superficie.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 90))
    superficie.blit(subtitulo, (ANCHO // 2 - subtitulo.get_width() // 2, 155))

    lineas = [
        "Proteje el poblado de las oleadas de enemigos",
        "",
        "WASD / Flechas: moverte      Mouse: apuntar",
        "Clic o ESPACIO: disparar",
        "E: reparar        U: mejorar casa",
        "T: construir torre de defensa",
    ]
    y = 260
    for linea in lineas:
        color = GRIS_CLARO if linea != lineas[0] else BLANCO
        texto = fuente_chica.render(linea, True, color)
        superficie.blit(texto, (ANCHO // 2 - texto.get_width() // 2, y))
        y += 32

    if (fase // 30) % 2 == 0:
        cta = fuente_media.render("Presiona ENTER o hace clic para jugar", True, VERDE)
        superficie.blit(cta, (ANCHO // 2 - cta.get_width() // 2, ALTO - 90))

    salir = fuente_chica.render("ESC para salir", True, GRIS)
    superficie.blit(salir, (ANCHO // 2 - salir.get_width() // 2, ALTO - 40))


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
        tecla_e = tecla_u = tecla_t = False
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
            juego.actualizar(teclas, mouse_click, tecla_e, tecla_u, tecla_t)
            juego.dibujar(pantalla)

        pygame.display.flip()
        reloj.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()