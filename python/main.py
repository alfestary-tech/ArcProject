from math import exp

import arcade

from builder import Builder
from level import Level
from player import Player
from settings import enemy_settings, player_settings, settings


PLAYER_MAX_HP = player_settings["max_hp"]
ENEMY_MAX_HP = enemy_settings["max_hp"]
FULLSCREEN = settings["fullscreen"]
WORLD_HEIGHT = settings["world_height"]
WORLD_WIDTH = settings["world_width"]


class MyGame(arcade.Window):
    # Создаёт окно, камеру и надписи для здоровья и прогресса.
    def __init__(self, width, height, title):
        super().__init__(width, height, title, resizable=True)
        self.camera = arcade.Camera2D()
        self.status = arcade.Text("", 20, height - 65, font_size=14)
        self.player_hp = arcade.Text(
            "", 20, height - 33, color=(110, 255, 195), font_size=16, bold=True
        )
        self.enemy_hp = arcade.Text(
            "", width - 20, height - 33, color=(255, 155, 110),
            font_size=16, bold=True, anchor_x="right"
        )

    # Готовит героя и уровень к началу игры или перезапуску.
    def setup(self):
        self.builder = Builder()
        self.player = Player(WORLD_WIDTH, self.builder, spawn_x=64)
        self.level = Level(self.builder)
        self.on_resize(self.width, self.height)

    # Подстраивает камеру и положение надписей под размер окна.
    def on_resize(self, width, height):
        if not hasattr(self, "level") or not width or not height:
            return
        self.camera.match_window()
        self.camera.zoom = max(width / 1280, height / WORLD_HEIGHT)
        self.status.y = height - 65
        self.player_hp.y = self.enemy_hp.y = height - 33
        self.enemy_hp.x = width - 20
        self.follow_player()

    # Ведёт камеру за героем и ограничивает обзор границами мира.
    def follow_player(self, delta_time=None):
        x, y = self.player.coord
        half_width = self.width / (2 * self.camera.zoom)
        half_height = self.height / (2 * self.camera.zoom)
        if delta_time is None:
            self.camera_target_y = y
        else:
            camera_x, camera_y = self.camera.position
            if not self.player.active_jump:
                margin = min(80, half_height * 0.25)
                self.camera_target_y = max(
                    y - margin, min(self.camera_target_y, y + margin)
                )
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

    # Рисует фон, игровой мир, героя и интерфейс поверх сцены.
    def on_draw(self):
        self.clear()
        self.default_camera.use()
        self.level.draw_background(self.rect)
        self.camera.use()
        self.level.draw()
        self.player.draw()
        self.default_camera.use()
        self.player_hp.text = f"Пепел   {self.player.hp}/{PLAYER_MAX_HP} HP"
        self.player_hp.draw()
        enemy = self.level.nearby_enemy(self.player)
        if enemy is not None:
            self.enemy_hp.text = f"Рыцарь   {enemy.hp}/{ENEMY_MAX_HP} HP"
            self.enemy_hp.draw()
        if self.level.complete:
            self.status.text = "Уровень пройден!   R — сыграть снова"
        elif self.level.shards:
            self.status.text = f"Осколков осталось: {len(self.level.shards)}"
        else:
            self.status.text = "Портал открыт! Поднимись наверх"
        self.status.draw()

    # Запускает удар по левой кнопке мыши, пока уровень не пройден.
    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT and not self.level.complete:
            self.player.start_attack()

    # Обрабатывает режим окна, перезапуск и команды героя.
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

    # Сообщает герою, какую клавишу отпустили.
    def on_key_release(self, symbol, modifiers):
        self.player.on_key_release(symbol)

    # Обновляет героя, уровень и камеру за один шаг игры.
    def on_update(self, delta_time):
        if not self.level.complete:
            self.player.update(WORLD_WIDTH)
            if self.level.update(self.player, delta_time):
                self.follow_player()
                return
            self.follow_player(delta_time)


# Создаёт и возвращает окно с подготовленным уровнем.
def setup_game(width=1280, height=720, title="Бездонная пустошь"):
    game = MyGame(width, height, title)
    game.setup()
    return game


# Применяет настройку полного экрана и запускает игровой цикл.
def main():
    game = setup_game()
    if FULLSCREEN:
        game.set_fullscreen(True)
    arcade.run()


if __name__ == "__main__":
    main()
