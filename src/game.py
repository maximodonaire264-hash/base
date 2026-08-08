"""
DEFENSA DE BASE
================
Un juego arcade donde debes proteger tu base de oleadas de enemigos
que vienen desde arriba de la pantalla.

Controles:
  - Flechas IZQUIERDA / DERECHA (o A / D): mover el cañón
  - ESPACIO: disparar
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
# CONFIGURACIÓN GENERAL
# ----------------------------------------------------------------------
ANCHO, ALTO = 800, 600
FPS = 60

# Colores
NEGRO       = (10, 10, 20)
BLANCO      = (240, 240, 240)
GRIS        = (90, 90, 100)
VERDE       = (60, 220, 100)
VERDE_OSCURO= (30, 120, 60)
ROJO        = (230, 60, 60)
NARANJA     = (240, 150, 40)
AMARILLO    = (250, 220, 80)
AZUL        = (80, 160, 240)
MORADO      = (180, 90, 220)

pygame.init()
pygame.display.set_caption("Defensa de Base")
pantalla = pygame.display.set_mode((ANCHO, ALTO))
reloj = pygame.time.Clock()

fuente_grande = pygame.font.SysFont("arial", 48, bold=True)
fuente_media  = pygame.font.SysFont("arial", 28, bold=True)
fuente_chica  = pygame.font.SysFont("arial", 20)

BASE_X = ANCHO // 2
BASE_Y = ALTO - 60


# ----------------------------------------------------------------------
# CLASES
# ----------------------------------------------------------------------
class Base:
    def __init__(self):
        self.vida_max = 100
        self.vida = self.vida_max
        self.ancho = 120
        self.alto = 40
        self.rect = pygame.Rect(BASE_X - self.ancho // 2, BASE_Y, self.ancho, self.alto)

    def recibir_dano(self, cantidad):
        self.vida -= cantidad
        if self.vida < 0:
            self.vida = 0

    def esta_destruida(self):
        return self.vida <= 0

    def dibujar(self, superficie):
        # Cuerpo de la base
        pygame.draw.rect(superficie, GRIS, self.rect, border_radius=6)
        pygame.draw.rect(superficie, BLANCO, self.rect, width=2, border_radius=6)
        # Bandera / núcleo
        centro = self.rect.center
        pygame.draw.circle(superficie, AZUL, centro, 10)

        # Barra de vida sobre la base
        barra_ancho = 160
        barra_x = BASE_X - barra_ancho // 2
        barra_y = self.rect.top - 22
        pygame.draw.rect(superficie, (50, 50, 50), (barra_x, barra_y, barra_ancho, 14), border_radius=4)
        proporcion = max(self.vida / self.vida_max, 0)
        color_vida = VERDE if proporcion > 0.5 else (NARANJA if proporcion > 0.25 else ROJO)
        pygame.draw.rect(superficie, color_vida, (barra_x, barra_y, barra_ancho * proporcion, 14), border_radius=4)
        pygame.draw.rect(superficie, BLANCO, (barra_x, barra_y, barra_ancho, 14), width=1, border_radius=4)


class Canon:
    """El cañón que el jugador mueve horizontalmente para disparar."""
    def __init__(self):
        self.x = float(BASE_X)
        self.y = BASE_Y - 15
        self.velocidad = 7
        self.ancho = 40
        self.alto = 20
        self.cooldown = 0
        self.cooldown_max = 14  # frames entre disparos

    def mover(self, direccion):
        self.x += direccion * self.velocidad
        self.x = max(30, min(ANCHO - 30, self.x))

    def actualizar(self):
        if self.cooldown > 0:
            self.cooldown -= 1

    def puede_disparar(self):
        return self.cooldown <= 0

    def disparar(self):
        self.cooldown = self.cooldown_max
        return Proyectil(self.x, self.y - 15)

    def dibujar(self, superficie):
        # base del cañón
        pygame.draw.polygon(
            superficie, AMARILLO,
            [(self.x - 20, self.y + 15), (self.x + 20, self.y + 15), (self.x, self.y - 15)]
        )
        pygame.draw.circle(superficie, NARANJA, (int(self.x), int(self.y - 5)), 8)


class Proyectil:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocidad = 10
        self.radio = 5

    def actualizar(self):
        self.y -= self.velocidad

    def fuera_de_pantalla(self):
        return self.y < -10

    def dibujar(self, superficie):
        pygame.draw.circle(superficie, AMARILLO, (int(self.x), int(self.y)), self.radio)
        pygame.draw.circle(superficie, BLANCO, (int(self.x), int(self.y)), self.radio, 1)


class Enemigo:
    def __init__(self, oleada):
        self.x = random.uniform(40, ANCHO - 40)
        self.y = -30
        # Dificultad progresiva
        self.velocidad = random.uniform(1.0, 1.6) + oleada * 0.08
        self.radio = random.randint(14, 20)
        self.vida_max = 1 + oleada // 3
        self.vida = self.vida_max
        self.color = random.choice([ROJO, MORADO, NARANJA])
        # Ligero balanceo lateral para que no sea una línea recta
        self.fase = random.uniform(0, math.pi * 2)
        self.amplitud = random.uniform(0, 25)
        self.x_base = self.x

    def actualizar(self):
        self.y += self.velocidad
        self.fase += 0.05
        self.x = self.x_base + math.sin(self.fase) * self.amplitud

    def recibir_impacto(self):
        self.vida -= 1
        return self.vida <= 0

    def ha_llegado_a(self, base_rect):
        return self.y + self.radio >= base_rect.top

    def dibujar(self, superficie):
        pygame.draw.circle(superficie, self.color, (int(self.x), int(self.y)), self.radio)
        pygame.draw.circle(superficie, NEGRO, (int(self.x), int(self.y)), self.radio, 2)
        if self.vida_max > 1:
            # mini barra de vida
            ancho = self.radio * 2
            x0 = self.x - self.radio
            y0 = self.y - self.radio - 10
            pygame.draw.rect(superficie, (40, 40, 40), (x0, y0, ancho, 5))
            pygame.draw.rect(superficie, VERDE, (x0, y0, ancho * (self.vida / self.vida_max), 5))


class Particula:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        angulo = random.uniform(0, math.pi * 2)
        vel = random.uniform(2, 5)
        self.vx = math.cos(angulo) * vel
        self.vy = math.sin(angulo) * vel
        self.vida = random.randint(15, 30)
        self.color = color

    def actualizar(self):
        self.x += self.vx
        self.y += self.vy
        self.vida -= 1

    def dibujar(self, superficie):
        if self.vida > 0:
            pygame.draw.circle(superficie, self.color, (int(self.x), int(self.y)), 3)


# ----------------------------------------------------------------------
# LÓGICA DEL JUEGO
# ----------------------------------------------------------------------
class Juego:
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.base = Base()
        self.canon = Canon()
        self.proyectiles = []
        self.enemigos = []
        self.particulas = []
        self.puntaje = 0
        self.oleada = 1
        self.enemigos_por_oleada = 6
        self.enemigos_restantes_oleada = self.enemigos_por_oleada
        self.temporizador_spawn = 0
        self.intervalo_spawn = 55
        self.game_over = False
        self.mensaje_oleada_timer = 90

    def spawnear_enemigo(self):
        self.enemigos.append(Enemigo(self.oleada))

    def nueva_oleada(self):
        self.oleada += 1
        self.enemigos_por_oleada += 2
        self.enemigos_restantes_oleada = self.enemigos_por_oleada
        self.intervalo_spawn = max(20, self.intervalo_spawn - 3)
        self.mensaje_oleada_timer = 90

    def crear_particulas(self, x, y, color, cantidad=12):
        for _ in range(cantidad):
            self.particulas.append(Particula(x, y, color))

    def actualizar(self, teclas):
        if self.game_over:
            return

        # --- Movimiento del cañón ---
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.canon.mover(-1)
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.canon.mover(1)
        self.canon.actualizar()

        if teclas[pygame.K_SPACE] and self.canon.puede_disparar():
            self.proyectiles.append(self.canon.disparar())

        # --- Spawn de enemigos ---
        if self.enemigos_restantes_oleada > 0:
            self.temporizador_spawn += 1
            if self.temporizador_spawn >= self.intervalo_spawn:
                self.temporizador_spawn = 0
                self.spawnear_enemigo()
                self.enemigos_restantes_oleada -= 1
        elif len(self.enemigos) == 0:
            self.nueva_oleada()

        if self.mensaje_oleada_timer > 0:
            self.mensaje_oleada_timer -= 1

        # --- Actualizar proyectiles ---
        for p in self.proyectiles[:]:
            p.actualizar()
            if p.fuera_de_pantalla():
                self.proyectiles.remove(p)

        # --- Actualizar enemigos ---
        for e in self.enemigos[:]:
            e.actualizar()
            if e.ha_llegado_a(self.base.rect):
                self.base.recibir_dano(12)
                self.crear_particulas(e.x, e.y, ROJO, 16)
                self.enemigos.remove(e)
                continue

        # --- Colisiones proyectil / enemigo ---
        for p in self.proyectiles[:]:
            for e in self.enemigos[:]:
                dist = math.hypot(p.x - e.x, p.y - e.y)
                if dist < e.radio:
                    if p in self.proyectiles:
                        self.proyectiles.remove(p)
                    if e.recibir_impacto():
                        self.crear_particulas(e.x, e.y, e.color)
                        self.enemigos.remove(e)
                        self.puntaje += 10 * self.oleada
                    break

        # --- Partículas ---
        for part in self.particulas[:]:
            part.actualizar()
            if part.vida <= 0:
                self.particulas.remove(part)

        if self.base.esta_destruida():
            self.game_over = True

    def dibujar_fondo(self, superficie):
        superficie.fill(NEGRO)
        # estrellas fijas simples
        random.seed(42)
        for _ in range(60):
            x = random.randint(0, ANCHO)
            y = random.randint(0, ALTO - 100)
            pygame.draw.circle(superficie, (60, 60, 80), (x, y), 1)
        random.seed()
        # suelo
        pygame.draw.rect(superficie, VERDE_OSCURO, (0, ALTO - 20, ANCHO, 20))

    def dibujar_hud(self, superficie):
        texto_puntaje = fuente_media.render(f"Puntaje: {self.puntaje}", True, BLANCO)
        superficie.blit(texto_puntaje, (15, 15))

        texto_oleada = fuente_media.render(f"Oleada: {self.oleada}", True, BLANCO)
        superficie.blit(texto_oleada, (ANCHO - texto_oleada.get_width() - 15, 15))

        if self.mensaje_oleada_timer > 0 and self.oleada > 1:
            aviso = fuente_grande.render(f"¡OLEADA {self.oleada}!", True, AMARILLO)
            superficie.blit(aviso, (ANCHO // 2 - aviso.get_width() // 2, 100))

    def dibujar(self, superficie):
        self.dibujar_fondo(superficie)
        self.base.dibujar(superficie)
        self.canon.dibujar(superficie)
        for p in self.proyectiles:
            p.dibujar(superficie)
        for e in self.enemigos:
            e.dibujar(superficie)
        for part in self.particulas:
            part.dibujar(superficie)
        self.dibujar_hud(superficie)

        if self.game_over:
            overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            superficie.blit(overlay, (0, 0))

            texto1 = fuente_grande.render("BASE DESTRUIDA", True, ROJO)
            texto2 = fuente_media.render(f"Puntaje final: {self.puntaje}  |  Llegaste a la oleada {self.oleada}", True, BLANCO)
            texto3 = fuente_chica.render("Presiona R para reiniciar o ESC para salir", True, GRIS)

            superficie.blit(texto1, (ANCHO // 2 - texto1.get_width() // 2, ALTO // 2 - 80))
            superficie.blit(texto2, (ANCHO // 2 - texto2.get_width() // 2, ALTO // 2 - 20))
            superficie.blit(texto3, (ANCHO // 2 - texto3.get_width() // 2, ALTO // 2 + 30))


# ----------------------------------------------------------------------
# BUCLE PRINCIPAL
# ----------------------------------------------------------------------
def main():
    juego = Juego()
    ejecutando = True

    while ejecutando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                ejecutando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    ejecutando = False
                elif evento.key == pygame.K_r and juego.game_over:
                    juego.reiniciar()

        teclas = pygame.key.get_pressed()
        juego.actualizar(teclas)
        juego.dibujar(pantalla)

        pygame.display.flip()
        reloj.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()