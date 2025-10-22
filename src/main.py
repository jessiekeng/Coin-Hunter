import pygame
import random
import sys

pygame.init()

# --- WINDOW SETTINGS ---
TILE_SIZE = 64
GRID_WIDTH = 10
GRID_HEIGHT = 8
INFO_HEIGHT = 50
WIDTH = GRID_WIDTH * TILE_SIZE
HEIGHT = GRID_HEIGHT * TILE_SIZE + INFO_HEIGHT

window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Robot Coin Collector")

# --- COLORS ---
FLOOR_COLOR = (40, 40, 40)
TEXT_COLOR = (255, 255, 255)

# --- LOAD IMAGES ---
robot_img = pygame.image.load("src/robot.png")
coin_img = pygame.image.load("src/coin.png")
door_img = pygame.image.load("src/door.png")
monster_img = pygame.image.load("src/monster.png")


robot_img = pygame.transform.scale(robot_img, (TILE_SIZE, TILE_SIZE))
coin_img = pygame.transform.scale(coin_img, (TILE_SIZE, TILE_SIZE))
door_img = pygame.transform.scale(door_img, (TILE_SIZE, TILE_SIZE))
monster_img = pygame.transform.scale(monster_img, (TILE_SIZE, TILE_SIZE))

# --- FONT ---
font = pygame.font.SysFont(None, 36)

# --- MAP LEGEND ---
# 0 = floor
# 1 = wall (not used)
# 2 = coin
# 3 = door
# 4 = robot
# 5 = monster

def new_game():
    """Initialize game state"""
    global grid, move_count, coins_left, robot_pos, monsters

    grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    
    # Randomly place coins
    for _ in range(5):
        x, y = random.randrange(GRID_WIDTH), random.randrange(GRID_HEIGHT)
        grid[y][x] = 2

    # Place door
    door_x, door_y = random.randrange(GRID_WIDTH), random.randrange(GRID_HEIGHT)
    grid[door_y][door_x] = 3

    # Place robot
    while True:
        x, y = random.randrange(GRID_WIDTH), random.randrange(GRID_HEIGHT)
        if grid[y][x] == 0:
            grid[y][x] = 4
            robot_pos = (x, y)
            break

    # Place monsters
    monsters = []
    for _ in range(2):
        x, y = random.randrange(GRID_WIDTH), random.randrange(GRID_HEIGHT)
        if grid[y][x] == 0:
            grid[y][x] = 5
            monsters.append((x, y))

    coins_left = sum(row.count(2) for row in grid)
    move_count = 0

def draw_window():
    """Draw all game elements"""
    window.fill(FLOOR_COLOR)

    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            tile = grid[y][x]
            pos = (x * TILE_SIZE, y * TILE_SIZE)
            if tile == 2:
                window.blit(coin_img, pos)
            elif tile == 3:
                window.blit(door_img, pos)
            elif tile == 4:
                window.blit(robot_img, pos)
            elif tile == 5:
                window.blit(monster_img, pos)

    # Draw move counter
    text = font.render(f"Moves: {move_count}   Coins left: {coins_left}", True, TEXT_COLOR)
    window.blit(text, (10, GRID_HEIGHT * TILE_SIZE + 10))
    pygame.display.flip()

def move_robot(dx, dy):
    global robot_pos, move_count, coins_left

    x, y = robot_pos
    nx, ny = x + dx, y + dy

    if nx < 0 or nx >= GRID_WIDTH or ny < 0 or ny >= GRID_HEIGHT:
        return  # can't move outside grid

    target = grid[ny][nx]

    if target == 5:
        new_game()
        return
    elif target == 2:
        coins_left -= 1
    elif target == 3:
        if coins_left == 0:
            win_screen()
            return
        else:
            return

    grid[y][x] = 0
    grid[ny][nx] = 4
    robot_pos = (nx, ny)
    move_count += 1

def move_monsters():
    global monsters
    new_positions = []
    for (x, y) in monsters:
        grid[y][x] = 0
        dx, dy = random.choice([(1,0), (-1,0), (0,1), (0,-1), (0,0)])
        nx, ny = x + dx, y + dy
        if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT and grid[ny][nx] == 0:
            new_positions.append((nx, ny))
            grid[ny][nx] = 5
        else:
            new_positions.append((x, y))
            grid[y][x] = 5
    monsters = new_positions

def win_screen():
    window.fill((0, 128, 0))
    text = font.render("You Win! Press F2 to Restart", True, TEXT_COLOR)
    window.blit(text, (80, HEIGHT // 2))
    pygame.display.flip()
    pygame.time.wait(2000)
    new_game()

# --- MAIN LOOP ---
new_game()

clock = pygame.time.Clock()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            elif event.key == pygame.K_F2:
                new_game()
            elif event.key == pygame.K_UP:
                move_robot(0, -1)
            elif event.key == pygame.K_DOWN:
                move_robot(0, 1)
            elif event.key == pygame.K_LEFT:
                move_robot(-1, 0)
            elif event.key == pygame.K_RIGHT:
                move_robot(1, 0)

    move_monsters()
    draw_window()
    clock.tick(10)
