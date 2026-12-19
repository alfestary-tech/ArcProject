import os


# Корневая папка проекта, независимо от места запуска игры.
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = f"{PROJECT_DIR}/assets"  # Папка с ресурсами игры.

# Для отображения хитбоксов укажите True, для скрытия — False.
SHOW_PLAYER_HITBOX = True  # Границы тела героя.
SHOW_PLAYER_ATTACK_HITBOX = True  # Зона удара героя.
SHOW_ENEMY_HITBOX = True  # Границы тела каждого рыцаря.
SHOW_ENEMY_ATTACK_HITBOX = True  # Зона удара рыцаря.

PLAYER_MAX_HP = 1000  # Здоровье героя при старте и возрождении.
PLAYER_SCALE = 1.5  # Во сколько раз увеличить героя.
# Ширина и высота хитбокса героя в пикселях с учётом масштаба.
PLAYER_SIZE = (52 * PLAYER_SCALE, 42 * PLAYER_SCALE)
PLAYER_ATTACK_RANGE = 1 / 3  # Дальность удара в долях ширины героя.
PLAYER_WINDUP = 0.2  # Подготовка к удару после нажатия ЛКМ, с.
PLAYER_ATTACK_DURATION = 0.2  # Длительность взмаха героя, с.
PLAYER_ATTACK_COOLDOWN = 1.0  # Минимум секунд между началами атак героя.
PLAYER_HIT_PROGRESS = 1 / 3  # Доля взмаха до проверки попадания.
PLAYER_STOMP_DAMAGE = 2  # Урон при приземлении на рыцаря сверху.
PLAYER_STOMP_COOLDOWN = 5.0  # Перезарядка удара сверху после попадания, с.
PLAYER_STOMP_HEIGHT = PLAYER_SIZE[1]  # Высота отскока в пикселях.
PLAYER_STOMP_MIN_OVERLAP = 0.5  # Минимальная доля ширины героя над рыцарем.
PLAYER_STOMP_DURATION = 0.22  # Длительность анимации удара вниз, с.

ENEMY_MAX_HP = 2  # Начальное здоровье каждого рыцаря.
ENEMY_DEATH_DURATION = 0.8  # Время падения и исчезновения рыцаря, с.
ENEMY_SIZE_RATIO = 0.9  # Размер рыцаря относительно размера героя.
ENEMY_ATTACK_RANGE = 0.5  # Дальность удара в долях ширины рыцаря.
ENEMY_WINDUP = 0.5  # Подготовка к удару после остановки рыцаря, с.
ENEMY_ATTACK_DURATION = 0.3  # Длительность взмаха рыцаря, с.
ENEMY_ATTACK_COOLDOWN = 2.0  # Минимум секунд между началами атак рыцаря.

FULLSCREEN = True  # True — запуск на весь экран, False — в окне.
WORLD_WIDTH = 2480  # Ширина игрового мира в пикселях.
WORLD_HEIGHT = 1440  # Высота игрового мира в пикселях.

# Платформы нумеруются с 1 в порядке списка PLATFORMS из level.py.
SHARD_PLATFORMS = (7, 15, 23)  # По одному осколку на каждой из площадок.
ENEMY_PLATFORMS = (3, 6, 11, 14, 19, 22)  # По одному рыцарю на площадку.
