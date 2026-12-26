import arcade

from dir_path import ASSETS
from enemy import RuinKnight
from stone_golem import StoneGolem
from settings import enemy_settings, player_settings, settings


ENEMY_PLATFORMS = settings["enemy_platforms"]
GOLEM_PLATFORMS = settings["golem_platforms"]
PLAYER_STOMP_DAMAGE = player_settings["stomp_damage"]
SHARD_PLATFORMS = settings["shard_platforms"]
SHOW_ENEMY_ATTACK_HITBOX = enemy_settings["show_attack_hitbox"]
SHOW_ENEMY_HITBOX = enemy_settings["show_hitbox"]


BACKGROUND = f"{ASSETS}/maps/ruins.png"
STONE = (20, 33, 48)
GOLD = (255, 202, 97)

# Центр X, высота верхней грани, ширина в координатах мира.
PLATFORMS = (
    # Нижний ярус — вправо.
    (270, 90, 210),
    (540, 175, 200),
    (830, 130, 300),
    (1120, 205, 190),
    (1400, 235, 210),
    (1690, 180, 300),
    (1980, 245, 190),
    (2240, 345, 210),
    # Средний ярус — влево.
    (1980, 460, 200),
    (1700, 540, 190),
    (1410, 485, 300),
    (1120, 565, 190),
    (840, 615, 200),
    (550, 555, 300),
    (260, 625, 190),
    (90, 740, 160),
    # Верхний ярус — вправо к порталу.
    (350, 850, 200),
    (630, 930, 190),
    (920, 870, 300),
    (1210, 945, 190),
    (1490, 1010, 200),
    (1780, 955, 300),
    (2070, 1030, 190),
    (2320, 1120, 220),
)


# Строит через Builder все площадки из списка PLATFORMS.
def build_parkour(builder):
    for center, y, span in PLATFORMS:
        left = center - span / 2
        right = center + span / 2
        builder.build(left, y - 18, right, y, figure="rect", color=STONE)


# Находит середину верхней грани платформы для размещения объектов.
def platform_center(platform):
    (left, _), (right, top) = platform
    return (left + right) / 2, top


class Level:
    # Строит уровень, расставляет рыцарей и осколки, задаёт точку выхода.
    def __init__(self, builder):
        self.background = arcade.load_texture(BACKGROUND)
        build_parkour(builder)
        self.platforms = builder.list_buildings
        self.enemies = arcade.SpriteList()
        self.dying_enemies = []
        # На общей площадке голем заменяет рыцаря.
        knights = [n for n in ENEMY_PLATFORMS if n not in GOLEM_PLATFORMS]
        for platform in self.selected_platforms(knights):
            self.enemies.append(RuinKnight(platform))
        for platform in self.selected_platforms(GOLEM_PLATFORMS):
            self.enemies.append(StoneGolem(platform))

        self.shards = set()
        for platform in self.selected_platforms(SHARD_PLATFORMS):
            x, y = platform_center(platform)
            self.shards.add((x, y + 30))
        self.exit_x, self.exit_y = platform_center(self.platforms[-1])
        self.complete = False

    # Проверяет номера и выдаёт выбранные площадки без повторов.
    def selected_platforms(self, numbers):
        count = len(self.platforms)
        for number in dict.fromkeys(numbers):
            if type(number) is not int or not 1 <= number <= count:
                raise ValueError(
                    f"Номер платформы {number} должен быть от 1 до {count}"
                )
            yield self.platforms[number - 1]

    # Выбирает рыцаря, чьё здоровье нужно показать на экране.
    def nearby_enemy(self, player):
        for enemy in self.enemies:
            if enemy.player_on_platform(player) or player.in_strike_range(enemy):
                return enemy
            if enemy.attack_time is not None and enemy.in_strike_range(player):
                return enemy
        return None

    # Снимает здоровье рыцаря и при нуле запускает анимацию смерти.
    def damage_enemy(self, enemy, damage):
        enemy.hp = max(0, enemy.hp - damage)
        if enemy.hp == 0:
            self.enemies.remove(enemy)
            enemy.start_death()
            self.dying_enemies.append(enemy)

    # Обрабатывает бой, возрождение героя, сбор осколков и победу.
    def update(self, player, delta_time=1 / 60):
        for enemy in self.dying_enemies.copy():
            if enemy.advance_death(delta_time):
                self.dying_enemies.remove(enemy)

        strike = player.advance_attack(delta_time)
        for enemy in self.enemies:
            bounds = enemy.collision_bounds()
            if player.lands_on(bounds):
                player.stomp(bounds)
                self.damage_enemy(enemy, PLAYER_STOMP_DAMAGE)
                break
        else:
            if strike:
                for enemy in list(self.enemies):
                    if player.in_strike_range(enemy):
                        self.damage_enemy(enemy, 1)

        for enemy in self.enemies:
            if enemy.update(delta_time, player):
                player.hp -= 1
        if player.hp <= 0:
            player.respawn()
            return True

        for shard in self.shards.copy():
            if player.hitbox.contains(*shard):
                self.shards.remove(shard)

        if not self.shards and player.hitbox.contains(self.exit_x, self.exit_y):
            self.complete = True
        return False

    # Рисует фон по размеру окна и слегка затемняет его.
    def draw_background(self, bounds):
        arcade.draw_texture_rect(self.background, bounds)
        arcade.draw_rect_filled(bounds, (4, 12, 32, 75))

    # Рисует платформы, рыцарей, их хитбоксы, осколки и портал.
    def draw(self):
        for (left, bottom), (right, top) in self.platforms:
            rect = arcade.rect.LRBT(left, right, bottom, top)
            arcade.draw_rect_filled(rect, STONE)
            arcade.draw_line(left, top - 2, right, top - 2, (160, 222, 209), 4)
            for x in (left + 9, right - 9):
                arcade.draw_circle_filled(x, bottom + 7, 2, GOLD)

        for enemy in self.dying_enemies:
            enemy.draw_body()
        for enemy in self.enemies:
            enemy.draw_body()
            if SHOW_ENEMY_HITBOX:
                arcade.draw_rect_outline(
                    enemy.collision_bounds(), arcade.color.RED, 1
                )
            if SHOW_ENEMY_ATTACK_HITBOX and enemy.attack_time is not None:
                bounds = enemy.attack_bounds()
                if enemy.attack_time < enemy.hit_time:
                    fill = (255, 155, 0, 65)
                    outline = arcade.color.ORANGE
                else:
                    fill = (255, 30, 30, 135)
                    outline = arcade.color.RED
                arcade.draw_rect_filled(bounds, fill)
                arcade.draw_rect_outline(bounds, outline, 2)
        for x, y in self.shards:
            arcade.draw_circle_filled(x, y, 18, (255, 191, 59, 60))
            arcade.draw_polygon_filled(
                [(x, y + 13), (x + 8, y), (x, y - 13), (x - 8, y)], GOLD
            )
            arcade.draw_triangle_filled(
                x, y + 12, x, y - 8, x - 7, y, (255, 249, 189)
            )

        x, y = self.exit_x, self.exit_y + 36
        color = GOLD if not self.shards else (138, 179, 197)
        arcade.draw_ellipse_filled(x, y, 48, 72, STONE)
        arcade.draw_ellipse_outline(x, y, 48, 72, color, 3)
        if not self.shards:
            arcade.draw_ellipse_filled(x, y, 34, 60, (255, 220, 147, 195))
