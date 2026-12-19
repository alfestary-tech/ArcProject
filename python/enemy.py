import arcade

from attack_animation import attack_pose
from settings import (
    ASSETS,
    ENEMY_ATTACK_COOLDOWN,
    ENEMY_ATTACK_DURATION,
    ENEMY_ATTACK_RANGE,
    ENEMY_DEATH_DURATION,
    ENEMY_MAX_HP,
    ENEMY_SIZE_RATIO,
    ENEMY_WINDUP,
    PLAYER_SIZE,
)


SPRITES = f"{ASSETS}/ruin_knight"
WALK_FRAMES = 6
IDLE_FRAMES = 4
ATTACK_FRAMES = 6
DEATH_FRAMES = 4
# На третьем кадре рыцарь вытягивает руку для удара.
HIT_TIME = ENEMY_WINDUP + 2 * ENEMY_ATTACK_DURATION / ATTACK_FRAMES
ATTACK_END = ENEMY_WINDUP + ENEMY_ATTACK_DURATION
FRAME_DURATION = 0.12
ENEMY_WIDTH = PLAYER_SIZE[0] * ENEMY_SIZE_RATIO
ENEMY_HEIGHT = PLAYER_SIZE[1] * ENEMY_SIZE_RATIO


class RuinKnight(arcade.Sprite):
    """Обычный противник, патрулирующий выбранную платформу."""

    def __init__(self, platform, patrol_speed=63):
        self.frames = {"right": {}, "left": {}}
        self.foot_offsets = {}
        max_height = 0
        for action, count in (
            ("walk", WALK_FRAMES),
            ("idle", IDLE_FRAMES),
            ("attack", ATTACK_FRAMES),
            ("death", DEATH_FRAMES),
        ):
            for side in ("right", "left"):
                suffix = "" if side == "right" else "_left"
                self.frames[side][action] = [
                    arcade.load_texture(f"{SPRITES}/{action}_{index}{suffix}.png")
                    for index in range(count)
                ]
                for texture in self.frames[side][action]:
                    # Отсекаем полупрозрачную тень под сапогами.
                    alpha = texture.image.getchannel("A")
                    # Последние кадры смерти уже полупрозрачны.
                    threshold = round(alpha.getextrema()[1] * 180 / 255)
                    mask = alpha.point(lambda a: 255 if a >= threshold else 0)
                    _, head, _, bottom = mask.getbbox()
                    if action in ("idle", "walk"):
                        max_height = max(max_height, bottom - head)
                    self.foot_offsets[texture] = bottom - texture.height / 2

        super().__init__(self.frames["right"]["idle"][0])
        self.hp = ENEMY_MAX_HP

        (left, _), (right, top) = platform
        self.scale = ENEMY_HEIGHT / max_height
        half_width = ENEMY_WIDTH / 2
        self.left_limit = left + half_width
        self.right_limit = right - half_width
        self.center_x = (self.left_limit + self.right_limit) / 2
        self.platform_left = left
        self.platform_right = right
        self.platform_top = top
        self.center_y = top + self.foot_offsets[self.texture] * self.scale_y
        self.facing = 1
        self.patrol_speed = patrol_speed
        self.animation_time = 0.0

        self.attack_time = None
        self.cooldown = 0.0

    def player_on_platform(self, player):
        (left, _), (right, bottom) = player.hitbox.get_coords()
        return (
            not player.active_jump
            and bottom == self.platform_top
            and left < self.platform_right
            and right > self.platform_left
        )

    def update(self, delta_time=1 / 60, player=None):
        """Возвращает True только в момент успешного удара."""
        self.cooldown = max(0.0, self.cooldown - delta_time)
        if self.attack_time is not None:
            return self.advance_attack(delta_time, player)

        step = self.patrol_speed * delta_time
        if player is not None and self.player_on_platform(player):
            dx = player.coord[0] - self.center_x
            if dx:
                self.facing = 1 if dx > 0 else -1
            gap = abs(dx) - ENEMY_WIDTH / 2 - player.hitbox.get_left_gran()
            if gap <= 0.000001:
                if self.cooldown <= 0.000001:
                    self.attack_time = 0.0
                    self.cooldown = ENEMY_ATTACK_COOLDOWN
                self.update_texture("idle", 0)
                return False
            step = min(step, gap)

        self.center_x += self.facing * step
        if self.center_x >= self.right_limit:
            self.center_x = self.right_limit
            self.facing = -1
        elif self.center_x <= self.left_limit:
            self.center_x = self.left_limit
            self.facing = 1

        self.animation_time += delta_time
        frame = int(self.animation_time / FRAME_DURATION) % WALK_FRAMES
        self.update_texture("walk", frame)
        return False

    def advance_attack(self, delta_time, player):
        previous = self.attack_time
        self.attack_time += delta_time
        hit = (
            previous < HIT_TIME <= self.attack_time
            and player is not None
            and self.in_strike_range(player)
        )
        if self.attack_time >= ATTACK_END:
            self.attack_time = None
            self.update_texture("idle", 0)
        else:
            # В наборе атаки две уникальные позы: щит и вытянутая рука.
            wind, thrust = self.attack_pose()
            if thrust > 0.1:
                self.update_texture("attack", 2)
            elif wind > 0.1:
                self.update_texture("attack", 0)
            else:
                self.update_texture("idle", 0)
        return hit

    def attack_pose(self):
        return attack_pose(
            self.attack_time, ENEMY_WINDUP, HIT_TIME, ATTACK_END
        )

    def start_death(self):
        self.attack_time = None
        self.animation_time = 0.0
        self.update_texture("death", 0)

    def advance_death(self, delta_time):
        """Возвращает True, когда рыцаря можно убрать с экрана."""
        self.animation_time += delta_time
        if self.animation_time >= ENEMY_DEATH_DURATION:
            return True
        progress = self.animation_time / ENEMY_DEATH_DURATION
        self.update_texture("death", int(progress * DEATH_FRAMES))
        # На последнем кадре плавно доводим прозрачность до полной.
        self.alpha = round(255 * min(1, DEATH_FRAMES * (1 - progress)))
        return False

    def draw_body(self):
        x, y = self.position
        if self.attack_time is not None:
            wind, thrust = self.attack_pose()
            # Сдвигаем только изображение, сохраняя координаты рыцаря.
            reach = ENEMY_WIDTH * ENEMY_ATTACK_RANGE
            x += self.facing * (reach * 0.7 * thrust - ENEMY_WIDTH * 0.1 * wind)
        rect = arcade.rect.XYWH(x, y, self.width, self.height)
        arcade.draw_texture_rect(self.texture, rect, alpha=self.alpha)

    def update_texture(self, action, frame):
        side = "right" if self.facing > 0 else "left"
        self.texture = self.frames[side][action][frame]
        offset = self.foot_offsets[self.texture] * self.scale_y
        self.center_y = self.platform_top + offset

    def collision_bounds(self):
        return arcade.rect.LBWH(
            self.center_x - ENEMY_WIDTH / 2,
            self.platform_top,
            ENEMY_WIDTH,
            ENEMY_HEIGHT,
        )

    def attack_bounds(self):
        body = self.collision_bounds()
        reach = ENEMY_WIDTH * ENEMY_ATTACK_RANGE
        left = body.right if self.facing > 0 else body.left - reach
        return arcade.rect.LBWH(left, body.bottom, reach, ENEMY_HEIGHT)

    def in_strike_range(self, player):
        bounds = self.attack_bounds()
        (left, top), (right, bottom) = player.hitbox.get_coords()
        if bottom >= bounds.top or top <= bounds.bottom:
            return False
        if self.facing > 0:
            return player.coord[0] >= self.center_x and left <= bounds.right
        return player.coord[0] <= self.center_x and right >= bounds.left
