import os
import time
import random
import pygame
import numpy as np
from collections import deque

# ---------------- CONFIG ----------------
DEFAULT_SIZE = 4
PANEL_WIDTH = 360
PADDING = 18
MOVE_LOG_LIMIT = 10

# Colors (Modern Flat)
BG = (250, 251, 253)
GRID_BG = (245, 247, 250)
TILE_BORDER = (200, 205, 210)
START_COLOR = (82, 150, 235)   # blue
GOAL_COLOR = (54, 199, 86)     # green
HOLE_COLOR = (230, 80, 80)     # red
FROZEN_COLOR = (235, 238, 241) # light gray
PLAYER_COLOR = (255, 140, 0)   # orange
TEXT_COLOR = (30, 34, 38)
BUTTON_BG = (255, 255, 255)
BUTTON_BORDER = (220, 225, 230)
BUTTON_ACTIVE = (225, 245, 255)

FONT_NAME = "Segoe UI"
FONT_SIZE = 18
BIGFONT_SIZE = 24

# Action mapping: only arrow keys
KEY_TO_ACTION = {
    pygame.K_LEFT: 0,
    pygame.K_DOWN: 1,
    pygame.K_RIGHT: 2,
    pygame.K_UP: 3,
}
ACTION_NAMES = ["LEFT", "DOWN", "RIGHT", "UP"]

# Animation
ANIM_DURATION = 0.12 

# -------------- UTILITIES ---------------
def tile_for_size(grid_size):
    # choose tile size for presentation
    if grid_size == 4:
        return 110
    return 64  # 8x8

def generate_map(grid_size, hole_prob=0.16):
    """Generate lake matrix with S and G placed and some holes.
       For 4x4 we keep goal at bottom-right for predictability in demo.
    """
    lake = np.full((grid_size, grid_size), 'F', dtype=str)
    lake[0,0] = 'S'
    if grid_size == 4:
        gr, gc = grid_size-1, grid_size-1
    else:
        # for 8x8 place goal near bottom-right but not always extreme to vary maps
        gr, gc = grid_size-1, grid_size-1
    lake[gr, gc] = 'G'

    total = grid_size * grid_size
    # number of holes scaled with size but capped
    num_holes = max(1, int(total * hole_prob))
    holes = set()
    attempts = 0
    while len(holes) < num_holes and attempts < total*5:
        idx = random.randrange(total)
        r, c = divmod(idx, grid_size)
        if lake[r, c] in ('S','G'): 
            attempts += 1
            continue
        lake[r, c] = 'H'
        holes.add((r,c))
        attempts += 1
    return lake

def bfs_shortest(lake, start, goal):
    """Return shortest path (list of (r,c)) ignoring holes."""
    n = len(lake)
    q = deque()
    q.append((start, [start]))
    seen = {start}
    while q:
        (r,c), path = q.popleft()
        if (r,c) == goal:
            return path
        for dr,dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0<=nr<n and 0<=nc<n and (nr,nc) not in seen and lake[nr,nc] != 'H':
                seen.add((nr,nc))
                q.append(((nr,nc), path + [(nr,nc)]))
    return []

# ---------------- GAME CLASS ----------------
class FrozenLakePro:
    def __init__(self, size=DEFAULT_SIZE):
        pygame.init()
        pygame.font.init()
        self.size = size
        self.tile = tile_for_size(size)
        self.grid_w = self.size * self.tile
        self.grid_h = self.size * self.tile
        self.width = self.grid_w + PANEL_WIDTH
        self.height = max(self.grid_h, 680)
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Frozen Lake — Professional Demo")

        # fonts
        try:
            self.font = pygame.font.SysFont(FONT_NAME, FONT_SIZE)
            self.bigfont = pygame.font.SysFont(FONT_NAME, BIGFONT_SIZE)
        except:
            self.font = pygame.font.SysFont(None, FONT_SIZE)
            self.bigfont = pygame.font.SysFont(None, BIGFONT_SIZE)

        # game state
        self.reset_state(keep_q=False)
        self.buttons = self.create_buttons()
        self.running = True

    def reset_state(self, keep_q=False):
        self.lake = generate_map(self.size)
        self.player = (0,0)
        self.done = False
        self.steps = 0
        self.move_log = []
        self.agent_mode = False
        self.last_action = None
        self.animating = False
        self.anim_start = 0
        self.anim_from = (0,0)
        self.anim_to = (0,0)
        self.agent_path = []
        if not keep_q:
            self.q_table = None
        # ensure panel and sizes recomputed
        self.tile = tile_for_size(self.size)
        self.grid_w = self.size * self.tile
        self.grid_h = self.size * self.tile
        self.width = self.grid_w + PANEL_WIDTH
        self.height = max(self.grid_h, 680)
        self.screen = pygame.display.set_mode((self.width, self.height))
        # log initial
        self.move_log.append(("New map generated", "info"))

    def create_buttons(self):
        # Define rectangle buttons in panel area
        x0 = self.grid_w + PADDING
        y0 = PADDING + 8
        bw = 120
        bh = 44
        gap = 12
        btns = {
            "4x4": pygame.Rect(x0, y0, bw, bh),
            "8x8": pygame.Rect(x0 + bw + gap, y0, bw, bh),
            "Restart": pygame.Rect(x0, y0 + bh + gap, bw, bh),
            "ToggleAgent": pygame.Rect(x0 + bw + gap, y0 + bh + gap, bw, bh),
        }
        return btns

    # drawing
    def draw(self):
        self.screen.fill(BG)
        self.draw_grid()
        self.draw_panel()
        pygame.display.flip()

    def draw_grid(self):
        # grid background
        grid_rect = pygame.Rect(0, 0, self.grid_w, self.grid_h)
        pygame.draw.rect(self.screen, GRID_BG, grid_rect)

        # tiles
        for r in range(self.size):
            for c in range(self.size):
                tile = self.lake[r,c]
                x = c*self.tile
                y = r*self.tile
                color = FROZEN_COLOR
                if tile == 'S':
                    color = START_COLOR
                elif tile == 'G':
                    color = GOAL_COLOR
                elif tile == 'H':
                    color = HOLE_COLOR
                # rounded rect block
                pygame.draw.rect(self.screen, color, (x+6, y+6, self.tile-12, self.tile-12), border_radius=8)
                # border
                pygame.draw.rect(self.screen, TILE_BORDER, (x+6, y+6, self.tile-12, self.tile-12), 2, border_radius=8)

        # agent path markers (if any)
        if self.agent_path:
            for (r,c) in self.agent_path:
                cx = c*self.tile + self.tile//2
                cy = r*self.tile + self.tile//2
                pygame.draw.circle(self.screen, (255,220,140), (cx,cy), max(6, self.tile//12))

        # player - animated
        px, py = self.get_player_draw_pos()
        pygame.draw.circle(self.screen, PLAYER_COLOR, (int(px), int(py)), int(self.tile*0.34))
        pygame.draw.circle(self.screen, (20,20,20), (int(px), int(py)), int(self.tile*0.34), 2)

    def get_player_draw_pos(self):
        if not self.animating:
            r,c = self.player
            cx = c*self.tile + self.tile//2
            cy = r*self.tile + self.tile//2
            return cx, cy
        # interpolate
        t = (time.time() - self.anim_start) / ANIM_DURATION
        t = max(0.0, min(1.0, t))
        fr_r, fr_c = self.anim_from
        to_r, to_c = self.anim_to
        x1 = fr_c*self.tile + self.tile//2
        y1 = fr_r*self.tile + self.tile//2
        x2 = to_c*self.tile + self.tile//2
        y2 = to_r*self.tile + self.tile//2
        # ease out
        t2 = 1 - (1 - t) * (1 - t)
        x = x1 + (x2 - x1) * t2
        y = y1 + (y2 - y1) * t2
        if t >= 1.0:
            self.animating = False
            # finalize move
            self.player = self.anim_to
            self.after_move_effects()
        return x, y

    def draw_panel(self):
        px = self.grid_w
        # panel bg
        pygame.draw.rect(self.screen, (255,255,255), (px, 0, PANEL_WIDTH, self.height))
        # Title
        self.screen.blit(self.bigfont.render("Frozen Lake — Pro", True, TEXT_COLOR), (px + PADDING, 8))
        # Buttons
        for name, rect in self.buttons.items():
            active = False
            if name == "4x4" and self.size == 4: active = True
            if name == "8x8" and self.size == 8: active = True
            bg = BUTTON_ACTIVE if active else BUTTON_BG
            pygame.draw.rect(self.screen, bg, rect, border_radius=8)
            pygame.draw.rect(self.screen, BUTTON_BORDER, rect, 2, border_radius=8)
            txt = self.font.render(name, True, TEXT_COLOR)
            self.screen.blit(txt, (rect.x + (rect.w - txt.get_width())//2, rect.y + (rect.h - txt.get_height())//2))
        # stats
        y = PADDING + 110
        self.screen.blit(self.font.render(f"Mode: {'AGENT' if self.agent_mode else 'HUMAN'}", True, TEXT_COLOR), (px+PADDING, y)); y += 26
        self.screen.blit(self.font.render(f"Grid: {self.size} x {self.size}", True, TEXT_COLOR), (px+PADDING, y)); y += 26
        self.screen.blit(self.font.render(f"Steps: {self.steps}", True, TEXT_COLOR), (px+PADDING, y)); y += 30

        # shortest path estimate
        goal_rc = tuple(np.argwhere(self.lake == 'G')[0])
        est = bfs_shortest(self.lake, self.player, goal_rc)
        est_txt = "No safe path" if not est else f"{len(est)-1} steps (safe)"
        self.screen.blit(self.font.render(f"Est. safe: {est_txt}", True, (90,90,90)), (px+PADDING, y)); y += 36

        # legend
        self.screen.blit(self.font.render("Legend:", True, TEXT_COLOR), (px+PADDING, y)); y += 22
        self.draw_legend(px+PADDING, y)
        y += 90

        # move log
        self.screen.blit(self.font.render("Move Log:", True, TEXT_COLOR), (px+PADDING, y)); y += 26
        for txt, typ in self.move_log[-MOVE_LOG_LIMIT:]:
            color = TEXT_COLOR
            if typ == "goal": color = GOAL_COLOR
            if typ == "hole": color = HOLE_COLOR
            if typ == "info": color = (110,110,110)
            self.screen.blit(self.font.render(txt, True, color), (px+PADDING, y))
            y += 15

        # footer hint
        y = self.height - 120
        hints = ["ARROWS: Move (HUMAN)", "SPACE: Toggle Agent", "M: Toggle 4x4/8x8", "R: Restart", "Q: Quit"]
        for h in hints:
            self.screen.blit(self.font.render(h, True, (120,120,120)), (px+PADDING, y)); y += 22

    def draw_legend(self, x, y):
        # small squares and labels
        r = 0
        items = [("Start", START_COLOR), ("Goal", GOAL_COLOR), ("Hole", HOLE_COLOR), ("Frozen", FROZEN_COLOR)]
        for label, col in items:
            pygame.draw.rect(self.screen, col, (x, y + r*22, 18, 18), border_radius=4)
            self.screen.blit(self.font.render(label, True, TEXT_COLOR), (x + 26, y + r*22))
            r += 1

    # game moves
    def request_move(self, action):
        if self.done or self.animating:
            return
        r,c = self.player
        nr, nc = r, c
        if action == 0 and c > 0:
            nc -= 1
        elif action == 1 and r < self.size-1:
            nr += 1
        elif action == 2 and c < self.size-1:
            nc += 1
        elif action == 3 and r > 0:
            nr -= 1
        next_rc = (nr, nc)
        # begin animation
        self.anim_from = self.player
        self.anim_to = next_rc
        self.anim_start = time.time()
        self.animating = True
        self.last_action = action

    def after_move_effects(self):
        # called when animation finishes
        self.steps += 1
        r,c = self.player
        tile = self.lake[r,c]
        if tile == 'G':
            self.move_log.append((f"🎉Congrates You Win in {self.steps} steps", "goal"))
            self.done = True
        elif tile == 'H':
            self.move_log.append(("Fell in hole — press R", "hole"))
            self.done = True
        else:
            self.move_log.append((f"Moved {ACTION_NAMES[self.last_action]}", "normal"))
        # recompute agent path if needed
        if not self.done:
            goal_rc = tuple(np.argwhere(self.lake == 'G')[0])
            self.agent_path = bfs_shortest(self.lake, self.player, goal_rc)

    # agent BFS step
    def agent_step_bfs(self):
        if self.done or self.animating:
            return
        goal_rc = tuple(np.argwhere(self.lake == 'G')[0])
        path = bfs_shortest(self.lake, self.player, goal_rc)
        if not path or len(path) < 2:
            self.move_log.append(("Agent: no safe path", "info"))
            self.done = True
            return
        nxt = path[1]
        dr = nxt[0] - self.player[0]
        dc = nxt[1] - self.player[1]
        act = None
        if dr == -1 and dc == 0: act = 3
        elif dr == 1 and dc == 0: act = 1
        elif dr == 0 and dc == -1: act = 0
        elif dr == 0 and dc == 1: act = 2
        if act is not None:
            self.request_move(act)

    # main loop
    def run(self):
        clock = pygame.time.Clock()
        last_agent_time = 0.0
        agent_interval = 0.45  # seconds
        while self.running:
            dt = clock.tick(60) / 1000.0
            now = time.time()
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    self.running = False
                elif ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_q:
                        self.running = False
                    elif ev.key == pygame.K_r:
                        self.reset_state()
                    elif ev.key == pygame.K_m:
                        self.size = 8 if self.size == 4 else 4
                        self.reset_state()
                        self.buttons = self.create_buttons()
                    elif ev.key == pygame.K_SPACE:
                        self.agent_mode = not self.agent_mode
                        self.move_log.append((f"Mode -> {'AGENT' if self.agent_mode else 'HUMAN'}", "info"))
                    elif ev.key in KEY_TO_ACTION and not self.agent_mode:
                        self.request_move(KEY_TO_ACTION[ev.key])
                elif ev.type == pygame.MOUSEBUTTONDOWN:
                    mx,my = ev.pos
                    for name, rect in self.buttons.items():
                        if rect.collidepoint(mx, my):
                            if name == "4x4":
                                self.size = 4
                                self.reset_state()
                                self.buttons = self.create_buttons()
                            elif name == "8x8":
                                self.size = 8
                                self.reset_state()
                                self.buttons = self.create_buttons()
                            elif name == "Restart":
                                self.reset_state()
                            elif name == "ToggleAgent":
                                self.agent_mode = not self.agent_mode
                                self.move_log.append((f"Mode -> {'AGENT' if self.agent_mode else 'HUMAN'}", "info"))
                            break

            # agent stepping
            if self.agent_mode and not self.done and not self.animating:
                if now - last_agent_time >= agent_interval:
                    self.agent_step_bfs()
                    last_agent_time = now

            # redraw
            self.draw()
        pygame.quit()

# -------------------- RUN --------------------
if __name__ == "__main__":
    # change cwd to script dir to keep saving consistent
    try:
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
    except Exception:
        pass

    # quick input prompt for default size
    size = DEFAULT_SIZE
    try:
        s = input("Select grid size (4 or 8) [default 4]: ").strip()
        if s:
            v = int(s)
            if v in (4,8):
                size = v
    except Exception:
        pass

    app = FrozenLakePro(size=size)
    app.run()