# ----------------------------------------------------------------------
# JUGADOR
# ----------------------------------------------------------------------
class Jugador:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radio = 16
        self.velocidad = 4.2
        self.vida_max = 100
        self.vida = self.vida_max
        self.angulo = 0.0
        self.cooldown = 0
        self.cooldown_max = 12
        self.invulnerable = 0
        self.oro = 90

    def mover(self, dx, dy):
        largo = math.hypot(dx, dy)
        if largo > 0:
            dx, dy = dx / largo, dy / largo
        self.x += dx * self.velocidad
        self.y += dy * self.velocidad
        self.x = max(self.radio, min(MUNDO_ANCHO - self.radio, self.x))
        self.y = max(self.radio, min(MUNDO_ALTO - self.radio, self.y))

    def apuntar(self, mundo_mx, mundo_my):
        self.angulo = math.atan2(mundo_my - self.y, mundo_mx - self.x)

    def actualizar(self):
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.invulnerable > 0:
            self.invulnerable -= 1

    def puede_disparar(self):
        return self.cooldown <= 0

    def disparar(self):
        self.cooldown = self.cooldown_max
        vx = math.cos(self.angulo) * 12
        vy = math.sin(self.angulo) * 12
        px = self.x + math.cos(self.angulo) * (self.radio + 5)
        py = self.y + math.sin(self.angulo) * (self.radio + 5)
        return Proyectil(px, py, vx, vy, "jugador", 1)

    def recibir_dano(self, cantidad):
        if self.invulnerable <= 0:
            self.vida = max(0, self.vida - cantidad)
            self.invulnerable = 30

    def dibujar(self, superficie, camara):
        sx, sy = camara.aplicar(self.x, self.y)
        color = AZUL if self.invulnerable == 0 or (self.invulnerable // 4) % 2 == 0 else BLANCO
        pygame.draw.circle(superficie, color, (int(sx), int(sy)), self.radio)
        pygame.draw.circle(superficie, BLANCO, (int(sx), int(sy)), self.radio, 2)
        fx = sx + math.cos(self.angulo) * (self.radio + 14)
        fy = sy + math.sin(self.angulo) * (self.radio + 14)
        pygame.draw.line(superficie, AMARILLO, (sx, sy), (fx, fy), 4)

