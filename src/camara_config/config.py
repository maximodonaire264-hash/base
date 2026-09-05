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

