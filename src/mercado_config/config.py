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
