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
