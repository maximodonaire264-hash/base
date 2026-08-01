import pygame
import random
import math

pygame.init()

ANCHO = 900
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Defensa de Bases")

reloj = pygame.time.Clock()

# Colores
BLANCO = (255, 255, 255)
NEGRO = (30, 30, 30)
VERDE = (0, 200, 0)
ROJO = (220, 50, 50)
AZUL = (50, 120, 255)
AMARILLO = (255, 255, 0)

fuente = pygame.font.SysFont("Arial", 24)

# Base
base_x = 80
base_y = ALTO // 2
vida = 20
dinero = 100

#Torre
torres = []

# Enemigos
enemigos = []

class Torre:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rango = 170
        self.recarga = 0

    def actualizar(self):
        if self.recarga > 0:
            self.recarga -= 1

        if self.recarga == 0:
            objetivo = None
            distancia = self.rango

            for e in enemigos:
                d = math.hypot(self.x - e.x, self.y - e.y)
                if d < distancia:
                    distancia = d
                    objetivo = e

            if objetivo:
                objetivo.vida -= 10
                self.recarga = 25

    def dibujar(self):
        pygame.draw.circle(pantalla, AZUL, (self.x, self.y), 18)
        pygame.draw.circle(pantalla, (80,80,255), (self.x,self.y), self.rango,1)


class Enemigo:
    def __init__(self):
        self.x = ANCHO + 20
        self.y = random.randint(50, ALTO - 50)
        self.velocidad = random.uniform(1.2, 2.2)
        self.vida = 30

    def mover(self):
        self.x -= self.velocidad

    def dibujar(self):
        pygame.draw.circle(pantalla, ROJO, (int(self.x), int(self.y)), 15)

        pygame.draw.rect(pantalla, ROJO, (self.x-15, self.y-25, 30, 5))
        pygame.draw.rect(pantalla, VERDE,
                         (self.x-15, self.y-25, self.vida, 5))

contador = 0

ejecutando = True

while ejecutando:

    reloj.tick(60)

    contador += 1

    if contador % 60 == 0:
        enemigos.append(Enemigo())

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False

        if evento.type == pygame.MOUSEBUTTONDOWN:

            if dinero >= 50:
                x, y = pygame.mouse.get_pos()
                torres.append(Torre(x, y))
                dinero -= 50

    pantalla.fill(NEGRO)

    pygame.draw.rect(pantalla, VERDE,
                     (30, ALTO//2-50, 50, 100))

    for torre in torres:
        torre.actualizar()
        torre.dibujar()

    for enemigo in enemigos[:]:
        enemigo.mover()
        enemigo.dibujar()

        if enemigo.vida <= 0:
            enemigos.remove(enemigo)
            dinero += 20
            continue

        if enemigo.x < base_x:
            enemigos.remove(enemigo)
            vida -= 1

    texto = fuente.render(
        f"Vida: {vida}   Dinero: {dinero}", True, BLANCO)
    pantalla.blit(texto, (10, 10))

    if vida <= 0:
        gameover = fuente.render("GAME OVER", True, AMARILLO)
        pantalla.blit(gameover, (350, 280))
        pygame.display.flip()
        pygame.time.wait(3000)
        ejecutando = False

    pygame.display.flip()

pygame.quit()
