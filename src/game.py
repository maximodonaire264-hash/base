TITLE = "Open City Defense"

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720

FPS = 60

TILE_SIZE = 32

WORLD_WIDTH = 300
WORLD_HEIGHT = 300

CAMERA_SPEED = 12


GRASS_COLOR = (78,176,58)
TREE_COLOR = (34,120,34)
FOREST_COLOR = (20,80,20)
WATER_COLOR = (60,120,255)
MOUNTAIN_COLOR = (130,130,130)
SAND_COLOR = (235,220,120)

BACKGROUND = (0,0,0)




class Camera:

    def __init__(self):
        self.x = 0
        self.y = 0


    def update(self, keys):

        if keys["left"]:
            self.x -= CAMERA_SPEED

        if keys["right"]:
            self.x += CAMERA_SPEED

        if keys["up"]:
            self.y -= CAMERA_SPEED

        if keys["down"]:
            self.y += CAMERA_SPEED


        max_x = WORLD_WIDTH*TILE_SIZE-SCREEN_WIDTH
        max_y = WORLD_HEIGHT*TILE_SIZE-SCREEN_HEIGHT


        self.x = max(0,min(self.x,max_x))
        self.y = max(0,min(self.y,max_y))

        import random


GRASS = 0
TREE = 1
FOREST = 2
WATER = 3
MOUNTAIN = 4
SAND = 5


class World:


    def __init__(self,width,height):

        self.width = width
        self.height = height

        self.tiles = []

        self.buildings = [
            [0 for x in range(width)]
            for y in range(height)
        ]

        self.generate()



    def generate(self):

        for y in range(self.height):

            row=[]

            for x in range(self.width):

                r=random.randint(0,100)


                if r < 60:
                    tile=GRASS

                elif r < 75:
                    tile=TREE

                elif r < 85:
                    tile=FOREST

                elif r < 92:
                    tile=WATER

                elif r < 98:
                    tile=MOUNTAIN

                else:
                    tile=SAND


                row.append(tile)


            self.tiles.append(row)



    def place_building(self,x,y,id):

        if x<0 or y<0:
            return False


        if x>=self.width or y>=self.height:
            return False


        if self.buildings[y][x]!=0:
            return False


        terreno=self.tiles[y][x]


        if terreno==WATER or terreno==MOUNTAIN:
            return False


        self.buildings[y][x]=id

        return True



    def remove_building(self,x,y):

        if self.buildings[y][x]==0:
            return False


        self.buildings[y][x]=0

        return True


@dataclass
class Building:

    id:int
    name:str
    cost:int
    color:tuple



BUILDINGS={

1:Building(1,"Calle",10,(80,80,80)),

2:Building(2,"Casa",100,(230,180,80)),

3:Building(3,"Comercio",250,(80,160,255)),

4:Building(4,"Industria",500,(140,140,140)),

5:Building(5,"Policia",1200,(40,40,220)),

6:Building(6,"Bomberos",900,(220,50,50)),

7:Building(7,"Hospital",1800,(255,255,255)),

8:Building(8,"Ejercito",5000,(50,120,50))

}

import pygame


font=pygame.font.SysFont("Arial",22)


money=50000
selected=2



def draw(screen):

    pygame.draw.rect(
        screen,
        (40,40,40),
        (0,0,1280,45)
    )


    txt=font.render(
        f"Dinero: ${money}",
        True,
        (255,255,255)
    )

    screen.blit(txt,(10,10))

    import pygame

from settings import *
from world import World, GRASS, TREE, FOREST, WATER, MOUNTAIN, SAND
from camera import Camera
from buildings import BUILDINGS
import ui


pygame.init()


screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

pygame.display.set_caption(TITLE)


clock = pygame.time.Clock()


# Crear mundo

world = World(
    WORLD_WIDTH,
    WORLD_HEIGHT
)


camera = Camera()


running = True


while running:


    clock.tick(FPS)


    # -------------------------
    # EVENTOS
    # -------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running=False



        # Selección edificios

        if event.type == pygame.KEYDOWN:


            if pygame.K_1 <= event.key <= pygame.K_8:

                ui.selected = event.key - pygame.K_0



        # Construir

        if event.type == pygame.MOUSEBUTTONDOWN:


            mx,my = pygame.mouse.get_pos()


            tile_x = (
                mx + camera.x
            ) // TILE_SIZE


            tile_y = (
                my + camera.y
            ) // TILE_SIZE



            # Click izquierdo

            if event.button == 1:


                edificio = BUILDINGS[ui.selected]


                if ui.money >= edificio.cost:


                    construido = world.place_building(
                        tile_x,
                        tile_y,
                        edificio.id
                    )


                    if construido:

                        ui.money -= edificio.cost




            # Click derecho eliminar

            if event.button == 3:


                if world.remove_building(
                    tile_x,
                    tile_y
                ):


                    ui.money += 50




    # -------------------------
    # CAMARA
    # -------------------------

    keys_pressed = pygame.key.get_pressed()


    keys = {

        "left":keys_pressed[pygame.K_a],
        "right":keys_pressed[pygame.K_d],
        "up":keys_pressed[pygame.K_w],
        "down":keys_pressed[pygame.K_s]

    }


    camera.update(keys)



    # -------------------------
    # DIBUJAR
    # -------------------------

    screen.fill(
        BACKGROUND
    )



    start_x = camera.x // TILE_SIZE
    start_y = camera.y // TILE_SIZE


    end_x = start_x + SCREEN_WIDTH//TILE_SIZE + 2
    end_y = start_y + SCREEN_HEIGHT//TILE_SIZE + 2



    for y in range(
        start_y,
        min(end_y,WORLD_HEIGHT)
    ):


        for x in range(
            start_x,
            min(end_x,WORLD_WIDTH)
        ):



            terreno = world.tiles[y][x]



            if terreno == GRASS:
                color=GRASS_COLOR

            elif terreno == TREE:
                color=TREE_COLOR

            elif terreno == FOREST:
                color=FOREST_COLOR

            elif terreno == WATER:
                color=WATER_COLOR

            elif terreno == MOUNTAIN:
                color=MOUNTAIN_COLOR

            else:
                color=SAND_COLOR




            px = (
                x*TILE_SIZE
                -
                camera.x
            )


            py = (
                y*TILE_SIZE
                -
                camera.y
            )



            pygame.draw.rect(
                screen,
                color,
                (
                    px,
                    py,
                    TILE_SIZE,
                    TILE_SIZE
                )
            )



            # Dibujar edificios

            edificio_id = world.buildings[y][x]



            if edificio_id != 0:


                edificio = BUILDINGS[edificio_id]


                pygame.draw.rect(

                    screen,

                    edificio.color,

                    (
                    px+5,
                    py+5,
                    TILE_SIZE-10,
                    TILE_SIZE-10
                    )

                )




    # Vista previa construcción

    mx,my = pygame.mouse.get_pos()


    tx = (
        mx + camera.x
    )//TILE_SIZE


    ty = (
        my + camera.y
    )//TILE_SIZE



    preview = pygame.Surface(
        (
        TILE_SIZE,
        TILE_SIZE
        ),
        pygame.SRCALPHA
    )


    preview.fill(
        (255,255,255,80)
    )


    screen.blit(

        preview,

        (
        tx*TILE_SIZE-camera.x,
        ty*TILE_SIZE-camera.y
        )

    )



    # UI

    ui.draw(screen)



    pygame.display.flip()



pygame.quit()