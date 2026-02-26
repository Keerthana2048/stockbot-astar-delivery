import pygame
import heapq
import math
import random

# ---------------- WINDOW ----------------
WIDTH, HEIGHT = 1100, 680
ROWS, COLS = 34, 55
CELL = WIDTH // COLS

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("StockBot Realistic City Delivery (A*)")
clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 13, True)
big_font = pygame.font.SysFont("arial", 18, True)

# ---------------- COLORS ----------------
GRASS = (170,210,170)
ROAD = (70,70,70)
ROAD_LINE = (230,230,230)
TREE = (40,140,60)
TREE_TRUNK = (100,70,30)

WAREHOUSE_COLOR = (255,170,60)
DELIVERED_COLOR = (120,220,120)

SHOP_COLORS = [
    (240,90,90),
    (90,200,120),
    (90,140,240),
    (240,210,90),
    (200,90,240)
]

HOUSE_COLORS = [
    (210,160,120),
    (180,140,200),
    (200,180,140),
    (170,190,210),
    (220,150,150)
]

# ---------------- GRID ----------------
grid = [[1 for _ in range(COLS)] for _ in range(ROWS)]

road_rows = [5,12,20,28]
road_cols = [6,15,25,35,45]

for r in road_rows:
    for c in range(COLS):
        grid[r][c] = 0

for c in road_cols:
    for r in range(ROWS):
        grid[r][c] = 0

warehouse = (5,6)

shop_positions = [
    (5,45),
    (20,15),
    (28,35),
    (12,25),
    (20,45)
]

shop_names = [
    "FOOD",
    "CLOTHES",
    "PHARMACY",
    "ELECTRONICS",
    "GROCERY"
]

# ---------------- DECOR ----------------
houses=[]
trees=[]

for r in road_rows:
    possible=[(r+1,c) for c in range(COLS)
              if r+1<ROWS and grid[r+1][c]==1]
    random.shuffle(possible)
    for i in range(min(5,len(possible))):
        houses.append(
            (possible[i][0],
             possible[i][1],
             random.choice(HOUSE_COLORS))
        )

for c in road_cols:
    possible=[(r,c+1) for r in range(ROWS)
              if c+1<COLS and grid[r][c+1]==1]
    random.shuffle(possible)
    for i in range(min(5,len(possible))):
        houses.append(
            (possible[i][0],
             possible[i][1],
             random.choice(HOUSE_COLORS))
        )

for _ in range(30):
    r=random.randint(0,ROWS-1)
    c=random.randint(0,COLS-1)
    if grid[r][c]==1:
        trees.append((r,c))

# ---------------- MESSAGE ----------------
message=""
message_timer=0
all_delivered=False

def show_message(text):
    global message,message_timer
    message=text
    message_timer=180

# ---------------- A* ----------------
def heuristic(a,b):
    return abs(a[0]-b[0])+abs(a[1]-b[1])

def astar(start,goal):

    open_set=[]
    heapq.heappush(open_set,(0,start))

    came={}
    g={start:0}

    while open_set:

        current=heapq.heappop(open_set)[1]

        if current==goal:

            path=[]
            while current in came:
                path.append(current)
                current=came[current]

            path.reverse()
            return path

        for dr,dc in [(1,0),(-1,0),(0,1),(0,-1)]:

            nr=current[0]+dr
            nc=current[1]+dc

            if 0<=nr<ROWS and 0<=nc<COLS and grid[nr][nc]==0:

                temp=g[current]+1

                if (nr,nc) not in g or temp<g[(nr,nc)]:

                    g[(nr,nc)]=temp
                    f=temp+heuristic((nr,nc),goal)

                    heapq.heappush(open_set,(f,(nr,nc)))
                    came[(nr,nc)]=current

    return []

# ---------------- REALISTIC ROBOT ----------------
class Robot:

    def __init__(self,pos):
        self.pos=pos
        self.path=[]
        self.step=0
        self.angle=0
        self.state="DELIVERING"

    def set_path(self,path):
        self.path=path
        self.step=0

    def update(self):

        if self.step<len(self.path):

            next_pos=self.path[self.step]

            dx=next_pos[1]-self.pos[1]
            dy=next_pos[0]-self.pos[0]

            self.angle=math.atan2(-dy,dx)

            self.pos=next_pos
            self.step+=1

        else:
            return True

        return False

    def draw(self):

        cx=self.pos[1]*CELL+CELL//2
        cy=self.pos[0]*CELL+CELL//2

        # shadow
        pygame.draw.circle(screen,(30,30,30),
                           (cx,cy+3),CELL//2-2)

        body_rect=pygame.Rect(0,0,CELL-6,CELL-10)
        body_rect.center=(cx,cy)

        robot_surface=pygame.Surface(
            body_rect.size, pygame.SRCALPHA)

        # body
        pygame.draw.rect(robot_surface,
                         (60,65,75),
                         (0,0,
                          body_rect.width,
                          body_rect.height),
                         border_radius=6)

        # cargo box
        pygame.draw.rect(robot_surface,
                         (255,180,60),
                         (body_rect.width//4,
                          4,
                          body_rect.width//2,
                          10),
                         border_radius=3)

        # sensor panel
        pygame.draw.rect(robot_surface,
                         (20,20,20),
                         (body_rect.width//4,
                          body_rect.height-14,
                          body_rect.width//2,
                          8),
                         border_radius=3)

        pygame.draw.circle(robot_surface,
                           (0,255,255),
                           (body_rect.width//2,
                            body_rect.height-10),
                           3)

        # wheels
        pygame.draw.rect(robot_surface,
                         (20,20,20),
                         (2,8,4,12))

        pygame.draw.rect(robot_surface,
                         (20,20,20),
                         (body_rect.width-6,8,4,12))

        rotated=pygame.transform.rotate(
            robot_surface,
            math.degrees(self.angle))

        rect=rotated.get_rect(center=(cx,cy))

        screen.blit(rotated,rect.topleft)

        # front light
        fx=int(cx+math.cos(self.angle)*12)
        fy=int(cy-math.sin(self.angle)*12)

        pygame.draw.circle(screen,
                           (0,255,180),
                           (fx,fy),3)

robot=Robot(warehouse)

targets=shop_positions.copy()
robot.set_path(astar(warehouse,targets[0]))

# ---------------- DRAW ----------------
def draw_city():

    global message_timer

    screen.fill(GRASS)

    # roads
    for r in range(ROWS):
        for c in range(COLS):

            if grid[r][c]==0:
                pygame.draw.rect(screen,
                                 ROAD,
                                 (c*CELL,r*CELL,
                                  CELL,CELL))

    # houses
    for r,c,color in houses:
        pygame.draw.rect(screen,
                         color,
                         (c*CELL,r*CELL,
                          CELL,CELL))

    # trees
    for r,c in trees:
        x=c*CELL+CELL//2
        y=r*CELL+CELL//2
        pygame.draw.rect(screen,
                         TREE_TRUNK,
                         (x-2,y,4,6))
        pygame.draw.circle(screen,
                           TREE,
                           (x,y-4),6)

    # warehouse
    r,c=warehouse
    pygame.draw.rect(screen,
                     WAREHOUSE_COLOR,
                     (c*CELL,r*CELL,
                      CELL,CELL))

    screen.blit(
        big_font.render("WAREHOUSE",
                        True,(0,0,0)),
        (c*CELL,r*CELL-18))

    # shops
    for i,(r,c) in enumerate(shop_positions):

        color=(DELIVERED_COLOR
               if all_delivered
               else SHOP_COLORS[i])

        pygame.draw.rect(screen,
                         color,
                         (c*CELL,r*CELL,
                          CELL,CELL))

        screen.blit(
            font.render(shop_names[i],
                        True,(0,0,0)),
            (c*CELL,r*CELL-14))

    # message
    if message_timer>0:
        pygame.draw.rect(screen,
                         (255,255,255),
                         (10,10,520,30))

        screen.blit(
            big_font.render(message,
                            True,(0,0,0)),
            (15,15))

        message_timer-=1

# ---------------- LOOP ----------------
running=True

while running:

    clock.tick(10)

    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

    reached=robot.update()

    if reached:

        if robot.state=="DELIVERING":

            if robot.pos in shop_positions:

                index=shop_positions.index(robot.pos)

                show_message(
                    f"Delivered to {shop_names[index]}"
                )

            if targets:
                targets.pop(0)

            if targets:
                robot.set_path(
                    astar(robot.pos,
                          targets[0]))
            else:
                robot.state="RETURNING"
                all_delivered=True

                show_message(
                    "All deliveries completed")

                robot.set_path(
                    astar(robot.pos,
                          warehouse))

        elif robot.state=="RETURNING":

            show_message(
                "Robot returned to warehouse")

    draw_city()
    robot.draw()

    pygame.display.update()

pygame.quit()