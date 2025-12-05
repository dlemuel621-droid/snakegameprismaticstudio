import pygame
import sys
import random
import os
import json
from datetime import datetime

# ================== INIT ==================
pygame.init()

WIDTH, HEIGHT = 720, 720
CELL_SIZE = 20
GRID_WIDTH = WIDTH // CELL_SIZE
GRID_HEIGHT = HEIGHT // CELL_SIZE

BASE_SPEED = 10  # base FPS

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Eater: Premium No-Emoji Edition")
clock = pygame.time.Clock()

# Try to init sound
try:
    pygame.mixer.init()
    SOUND_ON = True
except Exception:
    SOUND_ON = False

# Colors
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
GREEN  = (0, 255, 0)
DARK_GREEN = (0, 155, 0)
RED    = (255, 0, 0)
GRAY   = (40, 40, 40)
YELLOW = (255, 255, 0)
BLUE   = (0, 120, 255)
CYAN   = (0, 200, 200)
PURPLE = (180, 0, 180)
ORANGE = (255, 150, 0)
BROWN  = (150, 100, 50)
SAND   = (210, 180, 120)
ICEBLUE = (180, 220, 255)
NEON_BG = (10, 10, 30)

font = pygame.font.SysFont(None, 24)
big_font = pygame.font.SysFont(None, 56)

PROFILE_FILE = "snake_profile.json"

# ================== SOUND ==================
if SOUND_ON:
    def load_sound(name):
        try:
            return pygame.mixer.Sound(name)
        except Exception:
            return None
    SND_EAT = load_sound("eat.wav")
    SND_DIE = load_sound("die.wav")
    SND_POWER = load_sound("power.wav")
    try:
        pygame.mixer.music.load("music.mp3")
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
    except Exception:
        pass
else:
    SND_EAT = SND_DIE = SND_POWER = None


def play_sound(snd):
    if snd is not None and SOUND_ON:
        snd.play()


# ================== PROFILE / ECONOMY ==================

DEFAULT_PROFILE = {
    "snakebucks": 0,
    "best_score": 0,
    "unlocked_skins": ["Classic", "Neon"],
    "badges": []
}


def load_profile():
    if not os.path.exists(PROFILE_FILE):
        return DEFAULT_PROFILE.copy()
    try:
        with open(PROFILE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k, v in DEFAULT_PROFILE.items():
            if k not in data:
                data[k] = v
        return data
    except Exception:
        return DEFAULT_PROFILE.copy()


def save_profile(profile):
    try:
        with open(PROFILE_FILE, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2)
    except Exception:
        pass


# ================== SKINS ==================
SKINS = [
    {"id": "Classic", "name": "Classic", "head": YELLOW, "body": DARK_GREEN, "price": 0},
    {"id": "Neon",    "name": "Neon",    "head": CYAN,   "body": PURPLE,    "price": 0},
    {"id": "Fire",    "name": "Fire",    "head": ORANGE, "body": RED,       "price": 50},
    {"id": "Ocean",   "name": "Ocean",   "head": BLUE,   "body": GREEN,     "price": 50},
    {"id": "Galaxy",  "name": "Galaxy",  "head": (200, 200, 255), "body": (80, 0, 120), "price": 100},
    {"id": "Shadow",  "name": "Shadow",  "head": (120, 120, 120), "body": (40, 40, 40), "price": 120},
    {"id": "Xmas",    "name": "Christmas", "head": (220, 0, 0), "body": (0, 200, 0), "price": 0},  # event free in December
]

# ================== BIOMES & WEATHER ==================

BIOMES = [
    {
        "id": "forest",
        "name": "Forest Grove",
        "bg": (5, 40, 10),
        "grid": (20, 70, 25),
        "wall": (30, 100, 40),
        "weather": "none",
    },
    {
        "id": "desert",
        "name": "Desert Dunes",
        "bg": (210, 180, 110),
        "grid": (240, 210, 140),
        "wall": (180, 120, 60),
        "weather": "sand",
    },
    {
        "id": "ice",
        "name": "Frozen Lake",
        "bg": (180, 220, 255),
        "grid": (200, 240, 255),
        "wall": (160, 200, 230),
        "weather": "snow",
    },
    {
        "id": "neon",
        "name": "Neon City",
        "bg": NEON_BG,
        "grid": (40, 40, 80),
        "wall": (120, 0, 120),
        "weather": "rain",
    },
    {
        "id": "xmas",
        "name": "Christmas Plaza",
        "bg": (10, 40, 10),
        "grid": (20, 70, 20),
        "wall": (120, 0, 0),
        "weather": "snow",
    },
]

def is_christmas_season():
    try:
        m = datetime.now().month
        return m == 12
    except Exception:
        return False

# ================== PARTICLE WEATHER ==================

class Particle:
    def __init__(self, x, y, vy, ptype):
        self.x = x
        self.y = y
        self.vy = vy
        self.type = ptype

    def update(self):
        self.y += self.vy
        if self.y > HEIGHT:
            self.y = random.randint(-50, -10)
            self.x = random.randint(0, WIDTH)

    def draw(self, surf):
        if self.type == "snow":
            pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), 2)
        elif self.type == "rain":
            pygame.draw.line(surf, CYAN, (int(self.x), int(self.y)), (int(self.x), int(self.y) + 5), 1)
        elif self.type == "sand":
            pygame.draw.circle(surf, SAND, (int(self.x), int(self.y)), 2)


def make_weather_particles(biome):
    weather = biome["weather"]
    particles = []
    if weather == "none":
        return particles
    count = 80
    for _ in range(count):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        if weather == "snow":
            vy = random.uniform(0.5, 1.2)
        elif weather == "rain":
            vy = random.uniform(3, 5)
        else:  # sand
            vy = random.uniform(0.8, 1.8)
        particles.append(Particle(x, y, vy, weather))
    return particles

# ================== GAME MODES ==================

GAME_MODES = [
    {
        "id": "classic",
        "name": "Classic",
        "description": "Borders kill you.",
        "wrap": False,
        "moving_walls": False,
        "hunters": False,
        "ally": False,
        "hardcore": False,
    },
    {
        "id": "wrap",
        "name": "Wrap",
        "description": "Edges wrap around.",
        "wrap": True,
        "moving_walls": False,
        "hunters": False,
        "ally": False,
        "hardcore": False,
    },
    {
        "id": "chaos",
        "name": "Chaos",
        "description": "Walls, powerups, hunters, boss.",
        "wrap": False,
        "moving_walls": True,
        "hunters": True,
        "ally": False,
        "hardcore": False,
    },
    {
        "id": "hardcore",
        "name": "Hardcore",
        "description": "Fast, hunters, few powerups.",
        "wrap": False,
        "moving_walls": True,
        "hunters": True,
        "ally": False,
        "hardcore": True,
    },
    {
        "id": "allies",
        "name": "Squad",
        "description": "You and ally snake versus hunters.",
        "wrap": False,
        "moving_walls": False,
        "hunters": True,
        "ally": True,
        "hardcore": False,
    },
]

# ================== TITLES / BADGES ==================

TITLES = [
    (0, "[Tiny Worm]"),
    (10, "[Snake Rookie]"),
    (20, "[Snake Eater]"),
    (40, "[Serpent Master]"),
    (70, "[Legend of the Grid]"),
]

BADGE_DEFS = {
    "first_bite": "Eat your first food.",
    "twenty_club": "Score 20 or more in any mode.",
    "fifty_club": "Score 50 or more in any mode.",
    "xmas_spirit": "Play Christmas biome in December.",
    "hunter_dodger": "Survive with hunters active for a long time.",
}

def get_title_for_score(score):
    current = TITLES[0][1]
    for thresh, title in TITLES:
        if score >= thresh:
            current = title
    return current

# ================== WORLD HELPERS ==================

def random_free_cell(forbidden):
    while True:
        x = random.randint(0, GRID_WIDTH - 1)
        y = random.randint(0, GRID_HEIGHT - 1)
        if (x, y) not in forbidden:
            return (x, y)


def random_free_cell_for_mode(mode, forbidden):
    if mode["moving_walls"]:
        min_x, max_x = 4, GRID_WIDTH - 5
        min_y, max_y = 5, GRID_HEIGHT - 6
        while True:
            x = random.randint(min_x, max_x)
            y = random.randint(min_y, max_y)
            if (x, y) not in forbidden:
                return (x, y)
    else:
        return random_free_cell(forbidden)


def build_level(mode, level):
    static_walls = set()
    moving_walls = []
    if not mode["moving_walls"]:
        return static_walls, moving_walls

    if level >= 1:
        for x in range(3, GRID_WIDTH - 3):
            static_walls.add((x, 4))
            static_walls.add((x, GRID_HEIGHT - 5))
        for y in range(5, GRID_HEIGHT - 5):
            static_walls.add((3, y))
            static_walls.add((GRID_WIDTH - 4, y))

    base = 4 + 2 * level
    if mode["hardcore"]:
        base += 4
    num = min(base, 20)

    for _ in range(num):
        start = random_free_cell(static_walls)
        x, y = start
        if random.random() < 0.5:
            dx, dy = random.choice([-1, 1]), 0
            min_x, max_x = 2, GRID_WIDTH - 3
            min_y, max_y = y, y
        else:
            dx, dy = 0, random.choice([-1, 1])
            min_y, max_y = 2, GRID_HEIGHT - 3
            min_x, max_x = x, x
        moving_walls.append(
            {"x": x, "y": y, "dx": dx, "dy": dy,
             "min_x": min_x, "max_x": max_x,
             "min_y": min_y, "max_y": max_y}
        )
    return static_walls, moving_walls


def move_moving_walls(moving_walls):
    for wall in moving_walls:
        wall["x"] += wall["dx"]
        wall["y"] += wall["dy"]
        if wall["x"] < wall["min_x"] or wall["x"] > wall["max_x"]:
            wall["dx"] *= -1
            wall["x"] += wall["dx"] * 2
        if wall["y"] < wall["min_y"] or wall["y"] > wall["max_y"]:
            wall["dy"] *= -1
            wall["y"] += wall["dy"] * 2


def all_wall_positions(static_walls, moving_walls):
    pos = set(static_walls)
    for w in moving_walls:
        pos.add((w["x"], w["y"]))
    return pos


def get_safe_start(static_walls, moving_walls):
    walls = all_wall_positions(static_walls, moving_walls)
    candidates = [
        (GRID_WIDTH // 2, GRID_HEIGHT // 2),
        (GRID_WIDTH // 4, GRID_HEIGHT // 4),
        (3 * GRID_WIDTH // 4, GRID_HEIGHT // 4),
        (GRID_WIDTH // 4, 3 * GRID_HEIGHT // 4),
        (3 * GRID_WIDTH // 4, 3 * GRID_HEIGHT // 4),
    ]
    for pos in candidates:
        if pos not in walls:
            return pos
    return random_free_cell(walls)


# ================== POWERUPS, HUNTERS, ALLIES, BOSS ==================

POWERUP_TYPES = ["ghost", "slow", "bonus", "shield", "freeze"]
POWERUP_COLORS = {
    "ghost": (150, 150, 255),
    "slow": (255, 255, 150),
    "bonus": (255, 180, 0),
    "shield": (180, 255, 180),
    "freeze": (180, 220, 255),
}

def spawn_hunters(mode, level, forbidden):
    hunters = []
    if not mode["hunters"]:
        return hunters
    base = 1 + level // 2
    if mode["hardcore"]:
        base += 1
    num = min(base, 6)
    for _ in range(num):
        pos = random_free_cell_for_mode(mode, forbidden)
        hunters.append({"x": pos[0], "y": pos[1]})
        forbidden.add(pos)
    return hunters


def move_hunters(hunters, snakes, mode, walls):
    if not hunters:
        return
    heads = [s[0] for s in snakes if s]
    if not heads:
        return
    for h in hunters:
        hx, hy = h["x"], h["y"]
        target = min(heads, key=lambda p: abs(p[0] - hx) + abs(p[1] - hy))
        tx, ty = target
        dx = 0
        dy = 0
        if tx > hx:
            dx = 1
        elif tx < hx:
            dx = -1
        if ty > hy:
            dy = 1
        elif ty < hy:
            dy = -1

        candidates = []
        if dx != 0:
            candidates.append((hx + dx, hy))
        if dy != 0:
            candidates.append((hx, hy + dy))
        if not candidates:
            continue

        for nx, ny in candidates:
            if mode["wrap"]:
                nx %= GRID_WIDTH
                ny %= GRID_HEIGHT
            else:
                if nx < 0 or nx >= GRID_WIDTH or ny < 0 or ny >= GRID_HEIGHT:
                    continue
            if (nx, ny) not in walls:
                h["x"], h["y"] = nx, ny
                break


def draw_hunters(hunters):
    for h in hunters:
        rect = pygame.Rect(h["x"] * CELL_SIZE, h["y"] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, (255, 0, 200), rect)


def spawn_boss(mode, level):
    if not mode["hunters"]:
        return None
    if level < 10 or level % 10 != 0:
        return None
    width = 8
    x = GRID_WIDTH // 2 - width // 2
    y = 5
    return {"x": x, "y": y, "width": width, "dx": 1}


def move_boss(boss):
    if boss is None:
        return
    boss["x"] += boss["dx"]
    min_x, max_x = 3, GRID_WIDTH - boss["width"] - 3
    if boss["x"] < min_x or boss["x"] > max_x:
        boss["dx"] *= -1
        boss["x"] += boss["dx"] * 2


def boss_tiles(boss):
    if boss is None:
        return set()
    tiles = set()
    for i in range(boss["width"]):
        tiles.add((boss["x"] + i, boss["y"]))
    return tiles


def draw_boss(boss):
    if boss is None:
        return
    for (x, y) in boss_tiles(boss):
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, (255, 120, 0), rect)


def move_ally_snake(ally, food, walls, mode):
    if not ally:
        return ally
    head = ally[0]
    hx, hy = head
    fx, fy = food
    dx = 0
    dy = 0
    if fx > hx:
        dx = 1
    elif fx < hx:
        dx = -1
    if fy > hy:
        dy = 1
    elif fy < hy:
        dy = -1
    candidates = []
    if dx != 0:
        candidates.append((hx + dx, hy))
    if dy != 0:
        candidates.append((hx, hy + dy))
    random.shuffle(candidates)
    for nx, ny in candidates:
        if mode["wrap"]:
            nx %= GRID_WIDTH
            ny %= GRID_HEIGHT
        else:
            if nx < 0 or nx >= GRID_WIDTH or ny < 0 or ny >= GRID_HEIGHT:
                continue
        if (nx, ny) not in walls and (nx, ny) not in ally:
            ally.insert(0, (nx, ny))
            ally.pop()
            return ally
    return ally


# ================== DRAW HELPERS ==================

def draw_grid(biome):
    color = biome["grid"]
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(screen, color, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, color, (0, y), (WIDTH, y), 1)


def draw_walls(static_walls, moving_walls, biome):
    wall_color = biome["wall"]
    for (x, y) in static_walls:
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, wall_color, rect)
    for wall in moving_walls:
        rect = pygame.Rect(wall["x"] * CELL_SIZE, wall["y"] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, wall_color, rect)


# ================== MENUS ==================

def skin_shop_menu(profile):
    selected = 0
    while True:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    selected = (selected - 1) % len(SKINS)
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    selected = (selected + 1) % len(SKINS)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    skin = SKINS[selected]
                    sid = skin["id"]
                    if sid not in profile["unlocked_skins"] and skin["price"] > 0:
                        if profile["snakebucks"] >= skin["price"]:
                            profile["snakebucks"] -= skin["price"]
                            profile["unlocked_skins"].append(sid)
                            save_profile(profile)
                    return None

        screen.fill(BLACK)
        title = big_font.render("Snake Shop", True, YELLOW)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))

        sb = font.render("Snakebucks: {}".format(profile["snakebucks"]), True, GREEN)
        screen.blit(sb, sb.get_rect(center=(WIDTH // 2, 120)))

        skin = SKINS[selected]
        unlocked = skin["id"] in profile["unlocked_skins"]
        name = font.render("{}  ({} SB)".format(skin["name"], skin["price"]), True, WHITE)
        screen.blit(name, name.get_rect(center=(WIDTH // 2, 170)))

        status = "Unlocked" if unlocked else "Locked"
        col = GREEN if unlocked else RED
        st = font.render(status, True, col)
        screen.blit(st, st.get_rect(center=(WIDTH // 2, 200)))

        for i in range(5):
            rect = pygame.Rect(WIDTH // 2 - 2 * CELL_SIZE + i * CELL_SIZE, 260, CELL_SIZE, CELL_SIZE)
            color = skin["head"] if i == 4 else skin["body"]
            pygame.draw.rect(screen, color, rect)

        hint = font.render("LEFT/RIGHT browse | ENTER buy/select | ESC back", True, GRAY)
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

        pygame.display.flip()


def skin_menu(profile):
    selected = 0
    if is_christmas_season():
        if "Xmas" not in profile["unlocked_skins"]:
            profile["unlocked_skins"].append("Xmas")
            save_profile(profile)
    while True:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_TAB:
                    skin_shop_menu(profile)
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    selected = (selected - 1) % len(SKINS)
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    selected = (selected + 1) % len(SKINS)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    sid = SKINS[selected]["id"]
                    if sid in profile["unlocked_skins"]:
                        return selected

        screen.fill(BLACK)
        title = big_font.render("Snake Eater: Premium", True, GREEN)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 70)))

        info = font.render("Choose your snake (TAB = shop, ENTER = select)", True, WHITE)
        screen.blit(info, info.get_rect(center=(WIDTH // 2, 120)))

        if is_christmas_season():
            xmsg = font.render("Christmas event active. Xmas skin unlocked.", True, YELLOW)
            screen.blit(xmsg, xmsg.get_rect(center=(WIDTH // 2, 150)))

        skin = SKINS[selected]
        unlocked = skin["id"] in profile["unlocked_skins"]
        name_text = skin["name"]
        if not unlocked:
            name_text += " (Locked)"
        name = font.render(name_text, True, YELLOW if unlocked else RED)
        screen.blit(name, name.get_rect(center=(WIDTH // 2, 200)))

        for i in range(7):
            rect = pygame.Rect(WIDTH // 2 - 3 * CELL_SIZE + i * CELL_SIZE, 260, CELL_SIZE, CELL_SIZE)
            color = skin["head"] if i == 0 else skin["body"]
            pygame.draw.rect(screen, color, rect)

        sb = font.render("Snakebucks: {}".format(profile["snakebucks"]), True, GREEN)
        screen.blit(sb, (10, 10))

        hint = font.render("ESC quit | TAB shop | LEFT/RIGHT change", True, GRAY)
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

        pygame.display.flip()


def biome_menu():
    selected = 0
    while True:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    selected = (selected - 1) % len(BIOMES)
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    selected = (selected + 1) % len(BIOMES)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return selected

        biome = BIOMES[selected]

        screen.fill(biome["bg"])
        title = big_font.render("Choose Biome", True, WHITE)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))

        name = font.render(biome["name"], True, YELLOW)
        screen.blit(name, name.get_rect(center=(WIDTH // 2, 140)))

        wtxt = "Weather: {}".format(biome["weather"].capitalize() if biome["weather"] != "none" else "Clear")
        wsurf = font.render(wtxt, True, WHITE)
        screen.blit(wsurf, wsurf.get_rect(center=(WIDTH // 2, 170)))

        hint = font.render("LEFT/RIGHT change | ENTER select | ESC quit", True, WHITE)
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

        pygame.display.flip()


def mode_menu():
    selected = 0
    while True:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(GAME_MODES)
                if event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(GAME_MODES)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return selected

        screen.fill(BLACK)
        title = big_font.render("Select Mode", True, GREEN)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))

        for i, mode in enumerate(GAME_MODES):
            color = YELLOW if i == selected else WHITE
            y = 170 + i * 70
            name = font.render(mode["name"], True, color)
            screen.blit(name, name.get_rect(center=(WIDTH // 2, y)))
            desc = font.render(mode["description"], True, GRAY)
            screen.blit(desc, desc.get_rect(center=(WIDTH // 2, y + 22)))

        hint = font.render("UP/DOWN choose | ENTER play | ESC quit", True, WHITE)
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

        pygame.display.flip()


# ================== MAIN GAME LOOP ==================

def game_loop(profile, skin_index, biome_index, mode_index):
    skin = SKINS[skin_index]
    biome = BIOMES[biome_index]
    mode = GAME_MODES[mode_index]

    snakebucks_earned = 0
    badges_earned = []

    level = 1
    score = 0
    best_score = profile.get("best_score", 0)

    static_walls, moving_walls = build_level(mode, level)

    snake1 = [get_safe_start(static_walls, moving_walls)]
    ally_snake = []
    if mode["ally"]:
        ally_start = random_free_cell(set(snake1) | all_wall_positions(static_walls, moving_walls))
        ally_snake = [ally_start]

    direction1 = (1, 0)
    next_direction1 = direction1

    walls = all_wall_positions(static_walls, moving_walls)
    food = random_free_cell_for_mode(mode, set(snake1) | set(ally_snake) | walls)

    powerup = None
    next_powerup_time = pygame.time.get_ticks() + random.randint(8000, 14000)

    ghost_timer = 0
    slow_timer = 0
    freeze_timer = 0
    shield_charges = 0

    hunters = spawn_hunters(mode, level, set(snake1) | set(ally_snake) | walls | {food})
    boss = spawn_boss(mode, level)

    particles = make_weather_particles(biome)

    game_over = False
    new_high = False

    wall_move_counter = 0
    hunter_move_counter = 0
    base_wall_interval = 6
    base_hunter_interval = 4

    shockwave_cd = 0

    hunter_survival_timer = 0

    running = True
    while running:
        speed = BASE_SPEED + (level - 1) * (2 if not mode["hardcore"] else 3)
        if mode["hardcore"]:
            speed += 4
        clock.tick(speed)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if not game_over:
                    if event.key == pygame.K_w and direction1 != (0, 1):
                        next_direction1 = (0, -1)
                    elif event.key == pygame.K_s and direction1 != (0, -1):
                        next_direction1 = (0, 1)
                    elif event.key == pygame.K_a and direction1 != (1, 0):
                        next_direction1 = (-1, 0)
                    elif event.key == pygame.K_d and direction1 != (-1, 0):
                        next_direction1 = (1, 0)
                    if event.key == pygame.K_e and shockwave_cd == 0:
                        if snake1:
                            hx, hy = snake1[0]
                            for h in hunters:
                                dx = h["x"] - hx
                                dy = h["y"] - hy
                                if dx == 0 and dy == 0:
                                    continue
                                step_x = 1 if dx > 0 else -1 if dx < 0 else 0
                                step_y = 1 if dy > 0 else -1 if dy < 0 else 0
                                newx = h["x"] + step_x
                                newy = h["y"] + step_y
                                if 0 <= newx < GRID_WIDTH and 0 <= newy < GRID_HEIGHT:
                                    if (newx, newy) not in walls:
                                        h["x"], h["y"] = newx, newy
                            shockwave_cd = speed * 3
                else:
                    if event.key == pygame.K_r:
                        return "restart", snakebucks_earned, badges_earned
                    if event.key == pygame.K_m:
                        return "menu", snakebucks_earned, badges_earned

        if not game_over:
            if ghost_timer > 0:
                ghost_timer -= 1
            if slow_timer > 0:
                slow_timer -= 1
            if freeze_timer > 0:
                freeze_timer -= 1
            if shockwave_cd > 0:
                shockwave_cd -= 1

            if mode["hunters"] and not game_over:
                hunter_survival_timer += 1

            wall_move_counter += 1
            interval_walls = base_wall_interval * (2 if slow_timer > 0 else 1)
            if mode["moving_walls"] and wall_move_counter >= interval_walls:
                wall_move_counter = 0
                move_moving_walls(moving_walls)

            walls = all_wall_positions(static_walls, moving_walls)

            if boss is not None:
                move_boss(boss)
            boss_cells = boss_tiles(boss)

            hunter_move_counter += 1
            interval_hunters = base_hunter_interval * (2 if slow_timer > 0 else 1)
            if mode["hunters"] and freeze_timer <= 0 and hunter_move_counter >= interval_hunters:
                hunter_move_counter = 0
                move_hunters(hunters, [snake1, ally_snake], mode, walls)

            if mode["ally"] and ally_snake:
                ally_snake = move_ally_snake(ally_snake, food, walls, mode)

            snake1_alive = len(snake1) > 0

            if snake1_alive:
                direction1 = next_direction1
                h1 = snake1[0]
                nx1, ny1 = h1[0] + direction1[0], h1[1] + direction1[1]
                if mode["wrap"]:
                    nx1 %= GRID_WIDTH
                    ny1 %= GRID_HEIGHT
                else:
                    if nx1 < 0 or nx1 >= GRID_WIDTH or ny1 < 0 or ny1 >= GRID_HEIGHT:
                        if ghost_timer <= 0 and shield_charges == 0:
                            snake1_alive = False
                        elif ghost_timer <= 0 and shield_charges > 0:
                            shield_charges -= 1
                            nx1, ny1 = h1[0], h1[1]
                new_head1 = (nx1, ny1)
            else:
                new_head1 = None

            if ghost_timer <= 0:
                if snake1_alive:
                    lethal1 = False
                    if new_head1 in snake1 or new_head1 in ally_snake or new_head1 in walls or new_head1 in boss_cells:
                        lethal1 = True
                    if lethal1:
                        if shield_charges > 0:
                            shield_charges -= 1
                            new_head1 = snake1[0]
                        else:
                            snake1_alive = False

            for h in hunters:
                pos = (h["x"], h["y"])
                if snake1_alive and (pos in snake1 or new_head1 == pos) and ghost_timer <= 0:
                    if shield_charges > 0:
                        shield_charges -= 1
                    else:
                        snake1_alive = False
                if ally_snake and pos in ally_snake:
                    ally_snake.clear()

            if not snake1_alive and snake1:
                snake1.clear()

            if not snake1:
                game_over = True

            if not game_over:
                if snake1_alive:
                    snake1.insert(0, new_head1)

                if powerup is not None:
                    pos, p_type = powerup
                    trigger = False
                    if snake1_alive and new_head1 == pos:
                        trigger = True
                    if ally_snake and ally_snake[0] == pos:
                        trigger = True
                    if trigger:
                        if p_type == "ghost":
                            ghost_timer = speed * 5
                        elif p_type == "slow":
                            slow_timer = speed * 5
                        elif p_type == "bonus":
                            score += 5
                        elif p_type == "shield":
                            shield_charges = min(shield_charges + 1, 3)
                        elif p_type == "freeze":
                            freeze_timer = speed * 4
                        play_sound(SND_POWER)
                        powerup = None

                ate_food = False
                if snake1_alive and new_head1 == food:
                    ate_food = True
                if ally_snake and ally_snake[0] == food:
                    ate_food = True
                if ate_food:
                    if score == 0 and "first_bite" not in profile["badges"]:
                        badges_earned.append("first_bite")
                    score += 1
                    if score % 5 == 0:
                        snakebucks_earned += 1
                    play_sound(SND_EAT)

                    new_level = 1 + score // 6
                    if new_level != level:
                        level = new_level
                        static_walls, moving_walls = build_level(mode, level)
                        walls = all_wall_positions(static_walls, moving_walls)
                        hunters = spawn_hunters(mode, level, set(snake1) | set(ally_snake) | walls | {food})
                        boss = spawn_boss(mode, level)
                    walls = all_wall_positions(static_walls, moving_walls)
                    forbidden = set(snake1) | set(ally_snake) | walls | boss_tiles(boss)
                    for h in hunters:
                        forbidden.add((h["x"], h["y"]))
                    food = random_free_cell_for_mode(mode, forbidden)
                else:
                    if snake1_alive and snake1:
                        snake1.pop()

                now = pygame.time.get_ticks()
                if mode["moving_walls"] and mode["hunters"] and not mode["hardcore"]:
                    if powerup is None and now >= next_powerup_time:
                        walls = all_wall_positions(static_walls, moving_walls)
                        forbidden = set(snake1) | set(ally_snake) | walls | {food} | boss_tiles(boss)
                        for h in hunters:
                            forbidden.add((h["x"], h["y"]))
                        pos = random_free_cell_for_mode(mode, forbidden)
                        p_type = random.choice(POWERUP_TYPES)
                        powerup = (pos, p_type)
                        next_powerup_time = now + random.randint(10000, 18000)

            if game_over:
                play_sound(SND_DIE)
                if score > best_score:
                    profile["best_score"] = score
                    new_high = True

                if score >= 20 and "twenty_club" not in profile["badges"]:
                    badges_earned.append("twenty_club")
                if score >= 50 and "fifty_club" not in profile["badges"]:
                    badges_earned.append("fifty_club")
                if biome["id"] == "xmas" and is_christmas_season() and "xmas_spirit" not in profile["badges"]:
                    badges_earned.append("xmas_spirit")
                if mode["hunters"] and hunter_survival_timer > BASE_SPEED * 40 and "hunter_dodger" not in profile["badges"]:
                    badges_earned.append("hunter_dodger")

        for p in particles:
            p.update()

        screen.fill(biome["bg"])
        draw_grid(biome)
        draw_walls(static_walls, moving_walls, biome)

        for p in particles:
            p.draw(screen)

        rect = pygame.Rect(food[0] * CELL_SIZE, food[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, RED, rect)

        if powerup is not None:
            pos, p_type = powerup
            color = POWERUP_COLORS.get(p_type, WHITE)
            rect = pygame.Rect(pos[0] * CELL_SIZE, pos[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, color, rect)

        draw_hunters(hunters)
        draw_boss(boss)

        def draw_snake(snake, head_color, body_color):
            for i, (x, y) in enumerate(snake):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                color = head_color if i == 0 else body_color
                if ghost_timer > 0:
                    color = (
                        min(color[0] + 60, 255),
                        min(color[1] + 60, 255),
                        min(color[2] + 60, 255),
                    )
                pygame.draw.rect(screen, color, rect)

        draw_snake(snake1, skin["head"], skin["body"])
        if ally_snake:
            draw_snake(ally_snake, (200, 255, 200), (120, 200, 120))

        title = get_title_for_score(score)
        screen.blit(font.render(title, True, YELLOW), (8, 4))
        screen.blit(font.render("Mode: {}".format(mode["name"]), True, WHITE), (8, 24))
        screen.blit(font.render("Biome: {}".format(biome["name"]), True, WHITE), (8, 44))
        screen.blit(font.render("Score: {}".format(score), True, WHITE), (8, 64))
        screen.blit(font.render("Best: {}".format(profile.get("best_score", 0)), True, YELLOW), (8, 84))
        screen.blit(font.render("Snakebucks earned: {}".format(snakebucks_earned), True, GREEN), (8, 104))

        status_parts = []
        if ghost_timer > 0:
            status_parts.append("Ghost")
        if slow_timer > 0:
            status_parts.append("Slow walls")
        if freeze_timer > 0:
            status_parts.append("Hunters frozen")
        if shield_charges > 0:
            status_parts.append("Shield x{}".format(shield_charges))
        if mode["hunters"]:
            status_parts.append("Hunters")
        if boss is not None:
            status_parts.append("Boss")
        if mode["ally"] and ally_snake:
            status_parts.append("Ally")
        status = " | ".join(status_parts) if status_parts else "None"
        screen.blit(font.render("Status: " + status, True, WHITE), (8, HEIGHT - 22))

        controls = "Move: WASD | E: Shockwave | ESC quit"
        screen.blit(font.render(controls, True, WHITE), (8, HEIGHT - 42))

        if game_over:
            msg = big_font.render("GAME OVER", True, WHITE)
            screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
            score_msg = font.render("Score: {}   Snakebucks +{}".format(score, snakebucks_earned), True, GREEN)
            screen.blit(score_msg, score_msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
            if new_high:
                nh = font.render("New best score!", True, YELLOW)
                screen.blit(nh, nh.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10)))

            y = HEIGHT // 2 + 40
            if badges_earned:
                btitle = font.render("New badges unlocked:", True, YELLOW)
                screen.blit(btitle, btitle.get_rect(center=(WIDTH // 2, y)))
                y += 24
                for bid in badges_earned:
                    desc = BADGE_DEFS.get(bid, bid)
                    btxt = font.render("- " + desc, True, WHITE)
                    screen.blit(btxt, btxt.get_rect(center=(WIDTH // 2, y)))
                    y += 22

            hint = font.render("R = Restart  |  M = Menu", True, WHITE)
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

        pygame.display.flip()

    return "menu", snakebucks_earned, badges_earned


# ================== MAIN ==================

def main():
    profile = load_profile()
    if is_christmas_season() and "Xmas" not in profile["unlocked_skins"]:
        profile["unlocked_skins"].append("Xmas")
        save_profile(profile)

    while True:
        skin_index = skin_menu(profile)
        biome_index = biome_menu()
        mode_index = mode_menu()
        result, earned, new_badges = game_loop(profile, skin_index, biome_index, mode_index)

        profile["snakebucks"] += earned
        for bid in new_badges:
            if bid not in profile["badges"]:
                profile["badges"].append(bid)
        save_profile(profile)

        if result == "restart":
            result2, earned2, new_badges2 = game_loop(profile, skin_index, biome_index, mode_index)
            profile["snakebucks"] += earned2
            for bid in new_badges2:
                if bid not in profile["badges"]:
                    profile["badges"].append(bid)
            save_profile(profile)


if __name__ == "__main__":
    main()
