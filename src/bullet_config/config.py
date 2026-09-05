# ----------------------------------------------------------------------
# PROYECTIL
# ----------------------------------------------------------------------
class Proyectil:
    def __init__(self, x, y, vx, vy, dueño, dano):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.dueño = dueño  # "jugador" (incluye torres) o "enemigo"
        self.dano = dano
        self.radio = 5 if dueño == "jugador" else 6

    def actualizar(self):
        self.x += self.vx
        self.y += self.vy

    def fuera_de_rango(self):
        return not (-50 <= self.x <= MUNDO_ANCHO + 50 and -50 <= self.y <= MUNDO_ALTO + 50)

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        if -10 <= sx <= ANCHO + 10 and -10 <= sy <= ALTO + 10:
            color = AMARILLO if self.dueño == "jugador" else MAGENTA
            pygame.draw.circle(superficie, color, (int(sx), int(sy)), self.radio)
