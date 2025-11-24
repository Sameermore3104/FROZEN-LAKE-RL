import pygame
import gymnasium as gym
import numpy as np

# ============================
# LOAD Q-TABLE (Q-Learning)
# ============================
Q_TABLE_PATH = "frozenlake_qtable.npy"
q_table = np.load(Q_TABLE_PATH)

# ============================
# INITIALIZE ENVIRONMENT
# ============================
env = gym.make("FrozenLake-v1", is_slippery=False, render_mode=None)
state = env.reset()[0]

# ============================
# GAME WINDOW SETTINGS
# ============================
pygame.init()
TILE = 100
ROWS, COLS = 4, 4
WIDTH, HEIGHT = TILE * COLS, TILE * ROWS

win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Frozen Lake AI - Demo")

# Colors
BLUE = (80, 150, 255)
WHITE = (240, 240, 240)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
GREY = (170, 170, 170)

# Lake Layout from Gym
# S=start, F=frozen, H=hole, G=goal
lake_map = [
    "SFFF",
    "FHFH",
    "FFFH",
    "HFFG",
]

# Convert state number into row,col
def get_pos(state):
    return state // 4, state % 4

# Draw the entire map
def draw_map(agent_state):
    win.fill(WHITE)

    for r in range(ROWS):
        for c in range(COLS):
            tile = lake_map[r][c]
            color = GREY

            if tile == "S":
                color = BLUE
            elif tile == "H":
                color = BLACK
            elif tile == "G":
                color = GREEN

            pygame.draw.rect(win, color, (c*TILE, r*TILE, TILE, TILE))

    # Draw agent
    ar, ac = get_pos(agent_state)
    pygame.draw.circle(win, (255, 0, 0), (ac*TILE + TILE//2, ar*TILE + TILE//2), 25)

    pygame.display.update()

# ============================
# GAME LOOP (AI PLAYING)
# ============================
running = True
clock = pygame.time.Clock()

while running:
    clock.tick(1)  # move every 1 second

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    draw_map(state)

    # AI chooses best action
    action = np.argmax(q_table[state])

    # Apply action
    new_state, reward, terminated, truncated, info = env.step(action)

    state = new_state

    if terminated:
        draw_map(state)
        pygame.time.wait(2000)
        running = False

pygame.quit()
env.close()
