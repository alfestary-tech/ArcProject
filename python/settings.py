import os


# Корневая папка проекта, независимо от места запуска игры.
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = f"{PROJECT_DIR}/assets"  # Папка с ресурсами игры.

# Для отображения хитбоксов укажите True, для скрытия — False.
SHOW_PLAYER_HITBOX = True  # Границы тела героя.
SHOW_ENEMY_HITBOX = True  # Границы тела каждого рыцаря.
SHOW_ENEMY_ATTACK_HITBOX = True  # Зона удара рыцаря.

PLAYER_MAX_HP = 1000  # Здоровье героя при старте и возрождении.
PLAYER_SCALE = 1.5  # Во сколько раз увеличить героя.
# Ширина и высота хитбокса героя в пикселях с учётом масштаба.
PLAYER_SIZE = (52 * PLAYER_SCALE, 42 * PLAYER_SCALE)

ENEMY_MAX_HP = 2  # Начальное здоровье каждого рыцаря.
ENEMY_DEATH_DURATION = 0.8  # Время падения и исчезновения рыцаря, с.
ENEMY_SIZE_RATIO = 0.9  # Размер рыцаря относительно размера героя.
ENEMY_ATTACK_RANGE = 0.5  # Дальность удара в долях ширины рыцаря.
ENEMY_WINDUP = 0.5  # Подготовка к удару после остановки рыцаря, с.
ENEMY_ATTACK_DURATION = 0.3  # Длительность взмаха рыцаря, с.
ENEMY_ATTACK_COOLDOWN = 2.0  # Минимум секунд между началами атак рыцаря.

FULLSCREEN = True  # True — запуск на весь экран, False — в окне.
WORLD_WIDTH = 1920  # Ширина игрового мира в пикселях.
WORLD_HEIGHT = 1080  # Высота игрового мира в пикселях.

# Платформы нумеруются с 1 в порядке списка PLATFORMS из level.py.
ENEMY_PLATFORMS = (3, 6, 8, 11, 14, 16)  # По одному рыцарю на площадку.
