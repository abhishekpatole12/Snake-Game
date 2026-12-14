"""Snake: a retro LCD-style Snake game in one file.

Needs pygame-ce:   python -m pip install pygame-ce
Start the game:    python snake.py
"""

import math
import os
import random
from collections import deque
from pathlib import Path

import pygame

# =====================================================================
# SETTINGS: change these, save the file, then run the game again
# =====================================================================
GRID_WIDTH = 24        # board width in cells (keep it 8 or more)
GRID_HEIGHT = 18       # board height in cells (keep it 6 or more)
PIXEL_SIZE = 6         # one chunky "LCD pixel" (3 or more); a cell is 4 x 4

BG_COLOR = (199, 240, 216)     # pale green screen, as (red, green, blue)
DARK_COLOR = (67, 82, 61)      # the dark "switched on" pixels
FAINT_COLOR = (188, 228, 204)  # faint dot pattern behind the board

SPEEDS = (4, 5, 6, 7, 8, 10, 12, 14, 17)  # moves per second, levels 1-9
DEFAULT_LEVEL = 3              # speed level selected at the start (1-9)
DEFAULT_SOLID_WALLS = True     # False means wrap around to the other side
DEFAULT_MODE = "classic"       # "classic" or "campaign"

BONUS_EVERY = 5        # a bonus appears after this many regular foods
BONUS_SECONDS = 8.0    # how long the bonus stays on screen
BONUS_MULTIPLIER = 5   # food scores "level" points, bonus scores level x this

HIGH_SCORE_FILE = Path(__file__).with_name("highscore.txt")

# =====================================================================
# Values worked out from the settings (no need to edit)
# =====================================================================
CELL = PIXEL_SIZE * 4
BOARD_W = GRID_WIDTH * CELL
BOARD_H = GRID_HEIGHT * CELL
WINDOW_W = max(BOARD_W + 48, 576)
WINDOW_H = max(BOARD_H + 96, 480)
BOARD_X = (WINDOW_W - BOARD_W) // 2
BOARD_Y = 64 + (WINDOW_H - 88 - BOARD_H) // 2
FPS = 60               # screen redraws per second

# A direction is (change in x, change in y). On screens, y grows DOWNWARDS.
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)

STEERING_KEYS = {
    pygame.K_UP: UP, pygame.K_w: UP, pygame.K_8: UP, pygame.K_KP_8: UP,
    pygame.K_DOWN: DOWN, pygame.K_s: DOWN, pygame.K_2: DOWN, pygame.K_KP_2: DOWN,
    pygame.K_LEFT: LEFT, pygame.K_a: LEFT, pygame.K_4: LEFT, pygame.K_KP_4: LEFT,
    pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT, pygame.K_6: RIGHT, pygame.K_KP_6: RIGHT,
}
START_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)

# Number keys (top row and keypad) used to pick a speed on the start screen
NUMBER_KEYS = {}
for number in range(1, 10):
    NUMBER_KEYS[getattr(pygame, f"K_{number}")] = number
    NUMBER_KEYS[getattr(pygame, f"K_KP_{number}")] = number

# =====================================================================
# Pictures made from code: 1 = dark pixel, 0 = empty
# =====================================================================
SPRITES = {
    "head": ("1111", "1001", "1001", "1111"),
    "body": ("1111", "1111", "1111", "1111"),
    "food": ("0110", "1001", "1001", "0110"),
    "bonus": ("1001", "0110", "0110", "1001"),
}

# Our own tiny font: every character is 5 pixels wide and 7 rows tall
FONT = {
    " ": "00000 00000 00000 00000 00000 00000 00000",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 10001 11001 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    ":": "00000 00100 00100 00000 00100 00100 00000", "-": "00000 00000 00000 11111 00000 00000 00000",
    "/": "00001 00001 00010 00100 01000 10000 10000", "!": "00100 00100 00100 00100 00100 00000 00100",
    "<": "00010 00100 01000 10000 01000 00100 00010", ">": "01000 00100 00010 00001 00010 00100 01000",
}


# =====================================================================
# High score file
# =====================================================================
def load_high_score(path):
    """Return the saved high score, or 0 if the file is missing or damaged."""
    try:
        score = int(path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):   # can't read it, or it isn't a number
        return 0
    return score if 0 <= score < 1_000_000_000 else 0


def save_high_score(path, score):
    """Save the score. Return False (instead of crashing) if that fails."""
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_text(str(score), encoding="utf-8")
        os.replace(temp, path)      # swap the new file in, in one step
        return True
    except OSError:
        return False


# =====================================================================
# Game rules (no drawing in here)
# =====================================================================
class SnakeGame:
    """One round of Snake. Positions are (column, row) pairs on the grid."""

    def __init__(self, width=GRID_WIDTH, height=GRID_HEIGHT,
                 level=DEFAULT_LEVEL, solid_walls=DEFAULT_SOLID_WALLS,
                 mode=DEFAULT_MODE, campaign_level=1):
        self.width = width
        self.height = height
        self.level = level
        self.solid_walls = solid_walls
        self.mode = mode
        self.campaign_level = campaign_level
        self.campaign_target = campaign_level * 5
        self.obstacles = self.build_obstacles() if mode == "campaign" else set()

        x, y = width // 2, height // 2
        self.snake = deque([(x, y), (x - 1, y), (x - 2, y)])  # head comes first
        self.direction = RIGHT
        self.turns = deque()       # key presses waiting to be used

        self.score = 0
        self.foods_eaten = 0       # regular foods only
        self.over = False
        self.won = False
        self.food = None
        self.bonus = None
        self.bonus_time = 0.0      # seconds left on the bonus
        self.food = self.random_free_cell()

    def random_free_cell(self):
        """Pick a cell with no snake and no food on it. None if there isn't one."""
        taken = set(self.snake) | set(self.obstacles) | {self.food, self.bonus}
        free = [(x, y)
                for x in range(self.width)
                for y in range(self.height)
                if (x, y) not in taken]
        return random.choice(free) if free else None

    def build_obstacles(self):
        """Build a deterministic, level-shaped set of walls for campaign mode."""
        obstacles = set()
        center_x, center_y = self.width // 2, self.height // 2
        safe_zone = {
            (center_x - 2, center_y),
            (center_x - 1, center_y),
            (center_x, center_y),
            (center_x + 1, center_y),
            (center_x + 2, center_y),
            (center_x - 1, center_y - 1),
            (center_x - 1, center_y + 1),
        }
        for obstacle_number in range(self.campaign_level):
            side = -1 if obstacle_number % 2 == 0 else 1
            lane = 3 + obstacle_number
            x = center_x + side * lane
            y = center_y - 2 + (obstacle_number % 5)
            for length in range(2 + self.campaign_level // 3):
                if self.campaign_level % 2:
                    cell = (x, y + length)
                else:
                    cell = (x + length * side, y)
                if cell not in safe_zone and 0 <= cell[0] < self.width and 0 <= cell[1] < self.height:
                    obstacles.add(cell)

        for y in range(2, self.height - 2, 5):
            if self.campaign_level >= 6:
                obstacles.add((2, y))
            if self.campaign_level >= 8:
                obstacles.add((self.width - 3, y))
        return obstacles

    def queue_turn(self, new_direction):
        """Remember a turn, unless it repeats or reverses the one before it."""
        previous = self.turns[-1] if self.turns else self.direction
        opposite = (-previous[0], -previous[1])
        if new_direction in (previous, opposite):
            return
        if len(self.turns) < 3:
            self.turns.append(new_direction)

    def step(self):
        """Move the snake forward by one cell."""
        if self.over:
            return
        if self.turns:
            self.direction = self.turns.popleft()   # at most one turn per move

        head_x, head_y = self.snake[0]
        x = head_x + self.direction[0]
        y = head_y + self.direction[1]

        if self.solid_walls:
            if not (0 <= x < self.width and 0 <= y < self.height):
                self.over = True
                return
        else:
            x %= self.width        # % gives the remainder, so -1 becomes width-1
            y %= self.height

        new_head = (x, y)
        if new_head in self.obstacles:
            self.over = True
            return

        ate_food = new_head == self.food
        ate_bonus = new_head == self.bonus
        growing = ate_food or ate_bonus

        # If we are not growing, the tail moves away, so its cell is safe to enter
        body = list(self.snake) if growing else list(self.snake)[:-1]
        if new_head in body:
            self.over = True
            return

        self.snake.appendleft(new_head)
        if not growing:
            self.snake.pop()

        if ate_food:
            self.score += self.level
            self.foods_eaten += 1
            self.food = None
            if self.mode == "campaign" and self.foods_eaten >= self.campaign_target:
                self.won = True
                self.over = True
                return
        if ate_bonus:
            self.score += self.level * BONUS_MULTIPLIER
            self.bonus = None

        if len(self.snake) == self.width * self.height:    # board is full!
            self.won = True
            self.over = True
            return

        if self.food is None:
            self.food = self.random_free_cell()
        if ate_food and self.foods_eaten % BONUS_EVERY == 0:
            cell = self.random_free_cell()
            if cell is not None:
                self.bonus = cell
                self.bonus_time = BONUS_SECONDS

    def tick_bonus(self, seconds):
        """Count down the bonus timer and remove the bonus when it runs out."""
        if self.bonus is None or self.over:
            return
        self.bonus_time -= seconds
        if self.bonus_time <= 0:
            self.bonus = None
            if self.food is None:  # the bonus was using the last free cell
                self.food = self.random_free_cell()


# =====================================================================
# Drawing helpers
# =====================================================================
def draw_text(surface, text, y, size, x=None, right=None):
    """Write text with FONT. It is centred unless you give x or right."""
    width = (len(text) * 6 - 1) * size     # 5 pixels per letter + 1 space
    if right is not None:
        x = right - width
    elif x is None:
        x = (surface.get_width() - width) // 2
    dot = size - 1 if size > 2 else size   # the 1-pixel gap looks like an LCD
    for char in text.upper():
        for row_number, row in enumerate(FONT.get(char, FONT[" "]).split()):
            for column, bit in enumerate(row):
                if bit == "1":
                    pygame.draw.rect(surface, DARK_COLOR,
                                     (x + column * size, y + row_number * size, dot, dot))
        x += 6 * size


def draw_cell(surface, cell, sprite_name):
    """Draw one sprite in the given grid cell."""
    left = BOARD_X + cell[0] * CELL
    top = BOARD_Y + cell[1] * CELL
    for row_number, row in enumerate(SPRITES[sprite_name]):
        for column, bit in enumerate(row):
            if bit == "1":
                pygame.draw.rect(surface, DARK_COLOR,
                                 (left + column * PIXEL_SIZE, top + row_number * PIXEL_SIZE,
                                  PIXEL_SIZE - 1, PIXEL_SIZE - 1))


def make_background():
    """Paint the screen and its faint dots once, to reuse on every frame."""
    background = pygame.Surface((WINDOW_W, WINDOW_H))
    background.fill(BG_COLOR)
    for x in range(BOARD_X, BOARD_X + BOARD_W, PIXEL_SIZE):
        for y in range(BOARD_Y, BOARD_Y + BOARD_H, PIXEL_SIZE):
            pygame.draw.rect(background, FAINT_COLOR, (x, y, PIXEL_SIZE - 1, PIXEL_SIZE - 1))
    return background


# =====================================================================
# The window: screens, keyboard and timing
# =====================================================================
class App:
    def __init__(self):
        pygame.display.init()
        pygame.display.set_caption("Snake")
        self.screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.key.stop_text_input()   # no accent pop-ups when a letter is held
        self.clock = pygame.time.Clock()
        self.background = make_background()

        self.high_score = load_high_score(HIGH_SCORE_FILE)
        self.level = DEFAULT_LEVEL
        self.solid_walls = DEFAULT_SOLID_WALLS
        self.mode = DEFAULT_MODE
        self.campaign_level = 1
        self.state = "menu"            # "menu", "playing", "paused" or "over"
        self.game = None
        self.move_timer = 0.0
        self.new_record = False
        self.save_failed = False
        self.running = True

    # ---------- changing things ----------
    def record_high_score(self):
        """Save the current score if it beats the best one."""
        if self.game and self.game.score > self.high_score:
            self.high_score = self.game.score
            self.new_record = True
            self.save_failed = not save_high_score(HIGH_SCORE_FILE, self.high_score)

    def start_game(self):
        self.record_high_score()       # in case R was pressed mid-game
        self.game = SnakeGame(level=self.level, solid_walls=self.solid_walls,
                              mode=self.mode, campaign_level=self.campaign_level)
        self.move_timer = 0.0
        self.new_record = False
        self.save_failed = False
        self.state = "playing"

    def handle_key(self, key):
        if key == pygame.K_ESCAPE:
            self.running = False
        elif self.state == "menu":
            if key in NUMBER_KEYS:
                self.level = NUMBER_KEYS[key]
            elif key == pygame.K_m:
                self.mode = "campaign" if self.mode == "classic" else "classic"
            elif key in (pygame.K_LEFT, pygame.K_a):
                self.level = max(1, self.level - 1)
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.level = min(9, self.level + 1)
            elif key == pygame.K_LEFTBRACKET:
                if self.mode == "campaign":
                    self.campaign_level = max(1, self.campaign_level - 1)
            elif key == pygame.K_RIGHTBRACKET:
                if self.mode == "campaign":
                    self.campaign_level = min(9, self.campaign_level + 1)
            elif key in (pygame.K_UP, pygame.K_DOWN, pygame.K_w, pygame.K_s):
                self.solid_walls = not self.solid_walls
            elif key in START_KEYS:
                self.start_game()
        elif key == pygame.K_r:
            self.start_game()
        elif key == pygame.K_n and self.state == "over" and self.game.won:
            if self.mode == "campaign" and self.campaign_level < 9:
                self.campaign_level += 1
                self.start_game()
        elif self.state == "over":
            if key in START_KEYS:
                self.state = "menu"
        elif key == pygame.K_p:
            self.state = "paused" if self.state == "playing" else "playing"
        elif self.state == "playing" and key in STEERING_KEYS:
            self.game.queue_turn(STEERING_KEYS[key])

    def update(self, seconds):
        """Advance the game by the time that has passed."""
        if self.state != "playing":
            return
        self.game.tick_bonus(seconds)
        self.move_timer += seconds
        delay = 1 / SPEEDS[self.game.level - 1]     # seconds between moves
        if self.move_timer >= delay:
            self.move_timer = min(self.move_timer - delay, delay)
            self.game.step()
            if self.game.over:
                self.record_high_score()
                self.state = "over"

    # ---------- drawing ----------
    def draw_menu(self):
        top = (WINDOW_H - 480) // 2
        walls = "SOLID" if self.solid_walls else "WRAP"
        draw_text(self.screen, "SNAKE", top + 40, 12)
        draw_text(self.screen, f"SPEED < {self.level} >", top + 170, 4)
        draw_text(self.screen, f"WALLS: {walls}", top + 220, 4)
        draw_text(self.screen, f"MODE: {self.mode.upper()}  M: CHANGE", top + 265, 3)
        if self.mode == "campaign":
            draw_text(self.screen, f"CAMPAIGN [ {self.campaign_level} ]  GOAL {self.campaign_level * 5}",
                      top + 300, 3)
        draw_text(self.screen, "1-9 OR LEFT/RIGHT: SPEED", top + 335, 3)
        draw_text(self.screen, "UP/DOWN: WALLS  [/]: LEVEL", top + 370, 3)
        draw_text(self.screen, "ENTER: START  ESC: QUIT", top + 405, 3)
        draw_text(self.screen, f"HIGH SCORE {self.high_score}", top + 420, 3)

    def draw_border(self):
        p = PIXEL_SIZE
        box = pygame.Rect(BOARD_X - p, BOARD_Y - p, BOARD_W + 2 * p, BOARD_H + 2 * p)
        if self.game.solid_walls:
            pygame.draw.rect(self.screen, DARK_COLOR, box, p)
            return
        for x in range(box.left, box.right, 2 * p):       # dashed = wrap-around
            pygame.draw.rect(self.screen, DARK_COLOR, (x, box.top, p, p))
            pygame.draw.rect(self.screen, DARK_COLOR, (x, box.bottom - p, p, p))
        for y in range(box.top, box.bottom, 2 * p):
            pygame.draw.rect(self.screen, DARK_COLOR, (box.left, y, p, p))
            pygame.draw.rect(self.screen, DARK_COLOR, (box.right - p, y, p, p))

    def draw_board(self):
        game = self.game
        best = max(self.high_score, game.score)
        draw_text(self.screen, f"SCORE {game.score}", 20, 3, x=24)
        draw_text(self.screen, f"HI {best}", 20, 3, right=WINDOW_W - 24)
        if game.mode == "campaign":
            draw_text(self.screen, f"LEVEL {game.campaign_level}  {game.foods_eaten}/{game.campaign_target}",
                      48, 2)
        self.draw_border()

        for obstacle in game.obstacles:
            draw_cell(self.screen, obstacle, "body")

        if game.food is not None:
            draw_cell(self.screen, game.food, "food")
        if game.bonus is not None:
            draw_text(self.screen, f"BONUS {math.ceil(game.bonus_time)}", 20, 3)
            # blink during the last 3 seconds
            if game.bonus_time > 3 or int(game.bonus_time * 6) % 2 == 0:
                draw_cell(self.screen, game.bonus, "bonus")
        for index, cell in enumerate(game.snake):
            draw_cell(self.screen, cell, "head" if index == 0 else "body")

    def draw_panel(self, lines):
        """Draw a message box. lines is a list of (text, size) pairs."""
        width = max((len(text) * 6 - 1) * size for text, size in lines) + 48
        height = sum(7 * size + 16 for _, size in lines) + 32
        panel = pygame.Rect(0, 0, width, height)
        panel.center = (WINDOW_W // 2, BOARD_Y + BOARD_H // 2)
        pygame.draw.rect(self.screen, BG_COLOR, panel)
        pygame.draw.rect(self.screen, DARK_COLOR, panel, PIXEL_SIZE)
        y = panel.top + 24
        for text, size in lines:
            draw_text(self.screen, text, y, size)
            y += 7 * size + 16

    def draw(self):
        if self.state == "menu":
            self.screen.fill(BG_COLOR)
            self.draw_menu()
        else:
            self.screen.blit(self.background, (0, 0))
            self.draw_board()
            if self.state == "paused":
                self.draw_panel([("PAUSED", 6), ("P: RESUME", 3)])
            elif self.state == "over":
                record = "NEW HIGH SCORE!" if self.new_record else f"HIGH SCORE {self.high_score}"
                lines = [("YOU WIN!" if self.game.won else "GAME OVER", 6),
                         (f"SCORE {self.game.score}", 3), (record, 3)]
                if self.save_failed:
                    lines.append(("COULD NOT SAVE SCORE", 2))
                lines += [("R: PLAY AGAIN", 3)]
                if self.game.won and self.mode == "campaign" and self.campaign_level < 9:
                    lines.append(("N: NEXT LEVEL", 3))
                lines += [("ENTER: MENU", 3), ("ESC: QUIT", 3)]
                self.draw_panel(lines)
        pygame.display.flip()          # show the finished picture

    # ---------- the game loop ----------
    def run(self):
        while self.running:
            # Seconds since the last frame, capped so a stall can't cause a jump
            seconds = min(self.clock.tick(FPS) / 1000, 0.1)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:                # window close button
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
                elif event.type == pygame.WINDOWFOCUSLOST:   # auto-pause
                    if self.state == "playing":
                        self.state = "paused"
            self.update(seconds)
            self.draw()
        self.record_high_score()       # keep the score even if you quit mid-game
        pygame.quit()


if __name__ == "__main__":
    App().run()
