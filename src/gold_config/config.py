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
