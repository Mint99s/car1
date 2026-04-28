SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
TITLE = "Top-Down Racing Game"

COLORS = {
    'black': (0, 0, 0),
    'white': (255, 255, 255),
    'red': (255, 0, 0),
    'green': (0, 255, 0),
    'blue': (0, 0, 255),
    'yellow': (255, 255, 0),
    'gray': (128, 128, 128),
    'dark_gray': (64, 64, 64),
    'light_gray': (192, 192, 192),
    'grass': (34, 139, 34),
    'road': (105, 105, 105),
    'road_line': (255, 255, 255),
}

PLAYER_SPEED = {
    'acceleration': 0.3,
    'deceleration': 0.2,
    'max_speed': 8.0,
    'turn_speed': 4.0,
    'friction': 0.05
}

AI_SPEED = {
    'acceleration': 0.2,
    'deceleration': 0.2,
    'max_speed': 6.5,
    'turn_speed': 3.5,
    'friction': 0.05
}

GAME_CONFIG = {
    'num_ai_cars': 3,
    'laps_to_win': 3,
    'start_position': (600, 700),
    'start_angle': 90
}
