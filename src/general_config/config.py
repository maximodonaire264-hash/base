# ----------------------------------------------------------------------
# CONFIGURACION GENERAL
# ----------------------------------------------------------------------
ANCHO, ALTO = 900, 650
MUNDO_ANCHO, MUNDO_ALTO = 2600, 2000
FPS = 60

# Colores
NEGRO        = (10, 10, 15)
BLANCO       = (240, 240, 240)
GRIS         = (100, 100, 110)
GRIS_CLARO   = (150, 150, 160)
GRIS_OSCURO  = (55, 55, 65)
VERDE        = (60, 200, 100)
VERDE_OSCURO = (35, 110, 55)
VERDE_PASTO  = (46, 92, 58)
VERDE_PASTO2 = (40, 84, 52)
ROJO         = (230, 60, 60)
NARANJA      = (240, 150, 40)
AMARILLO     = (250, 220, 80)
AZUL         = (80, 160, 240)
AZUL_OSCURO  = (40, 90, 150)
MORADO       = (180, 90, 220)
MARRON       = (120, 80, 50)
MARRON_OSC   = (90, 60, 35)
TECHO        = (170, 70, 60)
CIAN         = (90, 220, 210)
ROJO_OSCURO  = (140, 40, 40)
MAGENTA      = (200, 80, 220)
ORO_COLOR    = (255, 210, 60)

pygame.init()
pygame.display.set_caption("Defensa de Base - Mundo Abierto")
pantalla = pygame.display.set_mode((ANCHO, ALTO))
reloj = pygame.time.Clock()

fuente_titulo = pygame.font.SysFont("arial", 50, bold=True)
fuente_grande = pygame.font.SysFont("arial", 44, bold=True)
fuente_media  = pygame.font.SysFont("arial", 26, bold=True)
fuente_chica  = pygame.font.SysFont("arial", 18)
fuente_mini   = pygame.font.SysFont("arial", 15, bold=True)


def dist(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


def obtener_sector(dx, dy):
    """Devuelve el sector (Militar/Comercial/Civil/Trabajo) segun el
    angulo del punto respecto al centro de un poblado."""
    angulo = math.degrees(math.atan2(dy, dx))
    if -135 <= angulo < -45:
        return "Militar"
    elif -45 <= angulo < 45:
        return "Comercial"
    elif 45 <= angulo < 135:
        return "Civil"
    else:
        return "Trabajo"


SECTOR_COLOR = {"Militar": (230, 110, 110), "Comercial": ORO_COLOR,
                "Civil": VERDE, "Trabajo": NARANJA}
SECTOR_REQUERIDO = {"torre": "Militar", "casa": "Civil",
                     "mercado": "Comercial", "taller": "Trabajo"}
NOMBRES_CONSTRUCCION = {"torre": "Torre", "muro": "Muro", "casa": "Casa",
                         "mercado": "Mercado", "taller": "Taller"}


