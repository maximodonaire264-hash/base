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
