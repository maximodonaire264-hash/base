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
