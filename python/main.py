from math import exp

import arcade

from builder import Builder
from dir_path import ASSETS
from level import Level
from player import Player
from settings import enemy_settings, player_settings, settings


PLAYER_MAX_HP = player_settings["max_hp"]
ENEMY_MAX_HP = enemy_settings["max_hp"]
FULLSCREEN = settings["fullscreen"]
WORLD_HEIGHT = settings["world_height"]
WORLD_WIDTH = settings["world_width"]
MENU_BUTTONS = ("play", "settings", "exit")
HEAT_SECONDS = settings["menu_heat_seconds"]


class MyGame(arcade.Window):
    # Создаёт окно, камеру и надписи для здоровья и прогресса.
    def __init__(self, width, height, title):
        super().__init__(width, height, title, resizable=True)
        self.camera = arcade.Camera2D()
        self.state = "menu"
        self.hovered = None
        self.heat = 0.0
        self.menu_background = arcade.load_texture(f"{ASSETS}/maps/background.png")
        self.buttons = {
            name: {
                mode: arcade.load_texture(f"{ASSETS}/buttons/{mode}/{name}.png")
                for mode in ("normal", "hover", "lava")
            }
            for name in MENU_BUTTONS
        }
        self.menu_title = arcade.Text(
            title, 0, 0, color=(255, 235, 206), bold=True,
            anchor_x="center", anchor_y="center"
        )
        self.options = [
            arcade.Text("", 0, 0, anchor_x="center", anchor_y="center")
            for _ in range(2)
        ]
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
        self.menu_title.x = width * 0.5
        self.menu_title.y = height * 0.88
        self.menu_title.font_size = min(width / 30, height / 16)
        self.hovered = None
        self.heat = 0.0
        self.camera.zoom = max(width / 1280, height / WORLD_HEIGHT)
        self.status.y = height - 65
        self.player_hp.y = self.enemy_hp.y = height - 33
        self.enemy_hp.x = width - 20
        self.follow_player()

    # Задаёт одну область для рисунка кнопки и проверки клика.
    def button_rect(self, index):
        width = min(self.width * 0.24, self.height * 0.45)
        return arcade.rect.XYWH(
            self.width * 0.81, self.height * (0.67 - index * 0.17),
            width, width / 3
        )

    # Находит кнопку под курсором на текущем экране.
    def button_at(self, x, y):
        count = len(self.options) if self.state == "settings" else len(MENU_BUTTONS)
        for index in range(count):
            left, right, bottom, top = self.button_rect(index).lrbt
            if left <= x <= right and bottom <= y <= top:
                return index
        return None

    # Сбрасывает нагрев при переходе на другой экран.
    def change_state(self, state):
        self.state = state
        self.hovered = None
        self.heat = 0.0

    # Рисует главное меню или параметры экрана поверх фона.
    def draw_menu(self):
        arcade.draw_texture_rect(self.menu_background, self.rect)
        self.menu_title.draw()
        if self.state == "settings":
            mode = "Вкл" if self.fullscreen else "Выкл"
            self.options[0].text = f"Полный экран — {mode}"
            self.options[1].text = "Назад"
            for index, label in enumerate(self.options):
                box = self.button_rect(index)
                arcade.draw_rect_filled(box, (18, 19, 25, 225))
                label.x, label.y = box.center
                label.font_size = box.width / 16
                label.color = (
                    (255, 193, 103) if index == self.hovered else arcade.color.WHITE
                )
                label.draw()
            return
        for index, name in enumerate(MENU_BUTTONS):
            box = self.button_rect(index)
            textures = self.buttons[name]
            active = index == self.hovered
            arcade.draw_texture_rect(textures["hover" if active else "normal"], box)
            if active and self.heat:
                arcade.draw_texture_rect(
                    textures["lava"], box, alpha=round(255 * self.heat)
                )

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
        if self.state != "game":
            self.draw_menu()
            return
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

    # Начинает нагрев заново при наведении на другую кнопку.
    def on_mouse_motion(self, x, y, dx, dy):
        if self.state != "game":
            index = self.button_at(x, y)
            if index != self.hovered:
                self.hovered = index
                self.heat = 0.0

    # Обрабатывает клик по меню или удар во время игры.
    def on_mouse_press(self, x, y, button, modifiers):
        if button != arcade.MOUSE_BUTTON_LEFT:
            return
        if self.state == "game":
            if not self.level.complete:
                self.player.start_attack()
            return
        index = self.button_at(x, y)
        if index is None:
            return
        if self.state == "settings":
            if index == 0:
                self.set_fullscreen(not self.fullscreen)
            else:
                self.change_state("menu")
        elif MENU_BUTTONS[index] == "play":
            self.change_state("game")
        elif MENU_BUTTONS[index] == "settings":
            self.change_state("settings")
        else:
            self.close()

    # Обрабатывает режим окна, перезапуск и команды героя.
    def on_key_press(self, key, modifiers):
        if key == arcade.key.F11:
            self.set_fullscreen(not self.fullscreen)
            return
        if key == arcade.key.ESCAPE:
            if self.state == "settings":
                self.change_state("menu")
            elif self.fullscreen:
                self.set_fullscreen(False)
            return
        if self.state != "game":
            return
        if key == arcade.key.M:
            self.change_state("menu")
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
        if self.state != "game":
            if self.state == "menu" and self.hovered is not None:
                self.heat = min(1.0, self.heat + delta_time / max(0.01, HEAT_SECONDS))
            return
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
