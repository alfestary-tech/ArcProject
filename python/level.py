from random import choice, uniform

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
STOMP_COLORS = ((255, 255, 255),)
PLAYER_HIT_COLORS = ((255, 45, 45), (225, 20, 20), (255, 75, 65))
HIT_COLORS = ((255, 246, 191), GOLD, (255, 126, 54))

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


class HitParticle(arcade.SpriteSolidColor):
    # Создаёт маленькую искру с собственной скоростью и временем жизни.
    def __init__(self, x, y, direction, colors, sizes):
        size = choice(sizes)
        super().__init__(size, size, x, y, color=choice(colors), angle=45)
        self.change_x = direction * uniform(55, 180)
        self.change_y = uniform(25, 155)
        self.life = uniform(0.18, 0.34)

    # Перемещает искру по дуге и плавно гасит её перед удалением.
    def update(self, delta_time=1 / 60):
        self.life -= delta_time
        if self.life <= 0:
            self.remove_from_sprite_lists()
            return
        self.center_x += self.change_x * delta_time
        self.change_y -= 580 * delta_time
        self.center_y += self.change_y * delta_time
        self.alpha = round(255 * min(1, self.life / 0.14))


class Level:
    # Строит уровень, расставляет рыцарей и осколки, задаёт точку выхода.
    def __init__(self, builder):
        self.background = arcade.load_texture(BACKGROUND)
        build_parkour(builder)
        self.platforms = builder.list_buildings
        self.enemies = arcade.SpriteList()
        self.dying_enemies = []
        self.particles = arcade.SpriteList()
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

    # Разбрасывает частицы в обе стороны от места попадания.
    def burst(self, x, y, colors, pairs, sizes=(2, 3, 4)):
        for _ in range(pairs):
            for direction in (-1, 1):
                self.particles.append(HitParticle(x, y, direction, colors, sizes))

    # Показывает попадание, снимает здоровье и при нуле запускает смерть.
    def damage_enemy(self, enemy, damage):
        if damage > 0 and enemy.hp > 0:
            self.burst(enemy.center_x, enemy.center_y, HIT_COLORS, 4)
        enemy.hp = max(0, enemy.hp - damage)
        if enemy.hp == 0:
            self.enemies.remove(enemy)
            enemy.start_death()
            self.dying_enemies.append(enemy)

    # Обрабатывает бой, возрождение героя, сбор осколков и победу.
    def update(self, player, delta_time=1 / 60):
        for particle in list(self.particles):
            particle.update(delta_time)
        for enemy in self.dying_enemies.copy():
            if enemy.advance_death(delta_time):
                self.dying_enemies.remove(enemy)

        strike = player.advance_attack(delta_time)
        for enemy in self.enemies:
            bounds = enemy.collision_bounds()
            if player.lands_on(bounds):
                player.stomp(bounds)
                self.burst(player.coord[0], bounds.top, STOMP_COLORS, 6)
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
                self.burst(*player.coord, PLAYER_HIT_COLORS, 4, sizes=(2, 3))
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
