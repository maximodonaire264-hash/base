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

