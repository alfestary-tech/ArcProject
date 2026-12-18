from math import exp

import arcade

from builder import Builder
from level import Level
from player import Player
from settings import FULLSCREEN, WORLD_HEIGHT, WORLD_WIDTH


class MyGame(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title, resizable=True)
        self.camera = arcade.Camera2D()
        self.status = arcade.Text("", 20, height - 33, font_size=14)

    def setup(self):
        self.builder = Builder()
        self.player = Player(WORLD_WIDTH, self.builder)
        self.player.coord[0] = 64
        self.level = Level(self.builder)
        self.on_resize(self.width, self.height)

    def on_resize(self, width, height):
        if not hasattr(self, "level") or not width or not height:
            return
        self.camera.match_window()
        self.camera.zoom = max(width / 1280, height / WORLD_HEIGHT)
        self.status.y = height - 33
        self.follow_player()

    def follow_player(self, delta_time=None):
        x, y = self.player.coord
        half_width = self.width / (2 * self.camera.zoom)
        half_height = self.height / (2 * self.camera.zoom)
        if delta_time is None:
            self.camera_target_y = y
        else:
            camera_x, camera_y = self.camera.position
            # Мелкие перепады между площадками не двигают камеру.
            if not self.player.active_jump:
                margin = min(80, half_height * 0.25)
                self.camera_target_y = max(
                    y - margin, min(self.camera_target_y, y + margin)
                )

            # В полёте следим только при приближении к краю экрана.
            limit = half_height * 0.65
            target_y = max(y - limit, min(self.camera_target_y, y + limit))
            smooth_x = 1 - exp(-10 * delta_time)
            smooth_y = 1 - exp(-6 * delta_time)
            x = camera_x + (x - camera_x) * smooth_x
            next_y = camera_y + (target_y - camera_y) * smooth_y
            edge = max(0, half_height - self.player.hitbox.get_up_gran())
            y = max(y - edge, min(next_y, y + edge))
        x = max(half_width, min(x, WORLD_WIDTH - half_width))
        y = max(half_height, min(y, WORLD_HEIGHT - half_height))
        self.camera.position = x, y

    def on_draw(self):
        self.clear()
        self.default_camera.use()
        self.level.draw_background(self.rect)
        self.camera.use()
        self.level.draw()
        self.player.draw()
        self.default_camera.use()
        if self.level.complete:
            self.status.text = "Уровень пройден!   R — сыграть снова"
        elif self.level.shards:
            self.status.text = f"Осколков осталось: {len(self.level.shards)}"
        else:
            self.status.text = "Портал открыт! Поднимись наверх"
        self.status.draw()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.F11:
            self.set_fullscreen(not self.fullscreen)
            return
        if key == arcade.key.ESCAPE and self.fullscreen:
            self.set_fullscreen(False)
            return
        if key == arcade.key.R:
            self.setup()
            return
        self.player.on_key_press(key)

    def on_key_release(self, symbol, modifiers):
        self.player.on_key_release(symbol)

    def on_update(self, delta_time):
        if not self.level.complete:
            self.player.update(WORLD_WIDTH)
            self.level.update(self.player)
            self.follow_player(delta_time)


def setup_game(width=1280, height=720, title="Бездонная пустошь"):
    game = MyGame(width, height, title)
    game.setup()
    return game


def main():
    game = setup_game()
    if FULLSCREEN:
        game.set_fullscreen(True)
    arcade.run()


if __name__ == "__main__":
    main()
