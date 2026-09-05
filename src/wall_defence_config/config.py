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

