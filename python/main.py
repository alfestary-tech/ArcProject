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
CONTROLS = (
    ("A или ←", "Влево"),
    ("D или →", "Вправо"),
    ("Пробел", "Прыжок"),
    ("ЛКМ", "Удар перед собой"),
    ("M", "Пауза и выход в меню"),
    ("R", "Начать уровень заново"),
    ("F11", "Переключить полный экран"),
    ("Esc", "Закрыть настройки"),
    ("Esc", "Выйти из полного экрана в игре"),
)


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
        fonts = ("Georgia", "Times New Roman", "DejaVu Serif")
        self.controls_title = arcade.Text(
            "Управление", 0, 0, font_name=fonts, color=(255, 222, 169),
            anchor_x="center", anchor_y="center"
        )
        self.control_rows = [
            (
                arcade.Text(key, 0, 0, color=(255, 208, 137), anchor_y="center"),
                arcade.Text(action, 0, 0, font_name=fonts, anchor_y="center"),
            )
            for key, action in CONTROLS
        ]
        self.settings_title = arcade.Text(
            "Настройки", 0, 0, font_name=fonts, color=(255, 222, 169),
            anchor_x="center", anchor_y="center"
        )
        self.fullscreen_label = arcade.Text(
            "Полный экран", 0, 0, font_name=fonts, anchor_y="center"
        )
        self.back_label = arcade.Text(
            "Назад", 0, 0, font_name=fonts, anchor_x="center", anchor_y="center"
        )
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
        self.layout_settings(width, height)
        self.hovered = None
        self.heat = 0.0
        self.camera.zoom = max(width / 1280, height / WORLD_HEIGHT)
        self.status.y = height - 65
        self.player_hp.y = self.enemy_hp.y = height - 33
        self.enemy_hp.x = width - 20
        self.follow_player()

    # Масштабирует панель и выравнивает переключатель и кнопку по правому краю.
    def layout_settings(self, width, height):
        scale = min(width / 1080, height / 720)
        x = min(width * 0.74, width - 290 * scale)
        y = height / 2
        self.panel = arcade.rect.XYWH(x, y, 492 * scale, 610 * scale)
        switch_y = y + 177 * scale
        back_y = y - 250 * scale
        self.settings_buttons = (
            arcade.rect.XYWH(x + 162 * scale, switch_y, 78 * scale, 40 * scale),
            arcade.rect.XYWH(x + 124 * scale, back_y, 154 * scale, 48 * scale),
        )
        self.settings_title.position = x, y + 251 * scale
        self.settings_title.font_size = 27 * scale
        self.fullscreen_label.position = x - 201 * scale, switch_y
        self.fullscreen_label.font_size = 22 * scale
        self.controls_title.position = x, y + 120 * scale
        self.controls_title.font_size = 19 * scale
        for index, (key, action) in enumerate(self.control_rows):
            row_y = y + (77 - index * 34) * scale
            key.position = x - 201 * scale, row_y
            action.position = x - 91 * scale, row_y
            key.font_size = action.font_size = 14 * scale
        self.back_label.position = x + 141 * scale, back_y
        self.back_label.font_size = 18 * scale

    # Задаёт одну область для рисунка кнопки и проверки клика.
    def button_rect(self, index):
        if self.state == "settings":
            return self.settings_buttons[index]
        width = min(self.width * 0.24, self.height * 0.45)
        return arcade.rect.XYWH(
            self.width * 0.81, self.height * (0.67 - index * 0.17),
            width, width / 3
        )

    # Находит кнопку под курсором на текущем экране.
    def button_at(self, x, y):
        buttons = self.settings_buttons if self.state == "settings" else MENU_BUTTONS
        for index in range(len(buttons)):
            left, right, bottom, top = self.button_rect(index).lrbt
            if left <= x <= right and bottom <= y <= top:
                return index
        return None

    # Сбрасывает нагрев при переходе на другой экран.
    def change_state(self, state):
        self.state = state
        self.hovered = None
        self.heat = 0.0

    # Рисует панель с золотой рамкой, переключателем и кнопкой возврата.
    def draw_settings(self):
        panel = self.panel
        x, y = panel.center
        scale = panel.width / 492
        gold = (218, 172, 109)
        arcade.draw_rect_filled(panel, (12, 17, 24, 235))
        arcade.draw_rect_outline(panel, gold, 1.5 * scale)
        inner = arcade.rect.XYWH(x, y, 480 * scale, panel.height - 12 * scale)
        arcade.draw_rect_outline(inner, (131, 105, 76), scale)
        self.settings_title.draw()
        line_y = y + 218 * scale
        for side in (-1, 1):
            arcade.draw_line(x + side * 12 * scale, line_y,
                             x + side * 201 * scale, line_y, gold, scale)
        arcade.draw_rect_filled(
            arcade.rect.XYWH(x, line_y, 8 * scale, 8 * scale), gold, tilt_angle=45
        )
        self.fullscreen_label.draw()
        self.controls_title.draw()
        for key, action in self.control_rows:
            key.draw()
            action.draw()
        switch, back = self.settings_buttons
        y = switch.y
        radius = switch.height / 2
        left, right = switch.left + radius, switch.right - radius
        track = (192, 99, 32) if self.fullscreen else (65, 77, 91)
        rim = (255, 227, 172) if self.hovered == 0 else gold
        for size, color in ((radius, rim), (radius - 2 * scale, track)):
            arcade.draw_rect_filled(
                arcade.rect.XYWH(switch.center_x, y, right - left, size * 2), color
            )
            for end in (left, right):
                arcade.draw_circle_filled(end, y, size, color)
        knob = right if self.fullscreen else left
        arcade.draw_circle_filled(knob, y, radius - 6 * scale, (255, 249, 235))

        fill = (116, 65, 32) if self.hovered == 1 else (48, 39, 34)
        arcade.draw_rect_filled(back, fill)
        arcade.draw_rect_outline(back, gold, 1.5 * scale)
        tip = back.left + 21 * scale
        arcade.draw_line(tip, back.y, tip + 21 * scale, back.y, gold, 2 * scale)
        for side in (-1, 1):
            arcade.draw_line(tip, back.y, tip + 7 * scale,
                             back.y + side * 7 * scale, gold, 2 * scale)
        self.back_label.draw()

    # Рисует главное меню или параметры экрана поверх фона.
    def draw_menu(self):
        arcade.draw_texture_rect(self.menu_background, self.rect)
        if self.state == "settings":
            self.draw_settings()
            return
        self.menu_title.draw()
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
