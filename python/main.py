import arcade

from builder import Builder
from level import Level
from player import Player


class MyGame(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        self.status = arcade.Text("", 20, height - 33, font_size=14)

    def setup(self):
        self.builder = Builder()
        self.player = Player(self.width, self.builder)
        self.player.coord[0] = self.width * 0.05
        self.level = Level(self.builder, self.width, self.height)

    def on_draw(self):
        self.clear()
        self.level.draw()
        self.player.draw()
        if self.level.complete:
            self.status.text = "Уровень пройден!   R — сыграть снова"
        elif self.level.shards:
            self.status.text = f"Осколков осталось: {len(self.level.shards)}"
        else:
            self.status.text = "Портал открыт! Поднимись наверх"
        self.status.draw()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.R:
            self.setup()
            return
        self.player.on_key_press(key)

    def on_key_release(self, symbol, modifiers):
        self.player.on_key_release(symbol)

    def on_update(self, delta_time):
        if not self.level.complete:
            self.player.update(self.width)
            self.level.update(self.player)


def setup_game(width=1280, height=720, title="Бездонная пустошь"):
    game = MyGame(width, height, title)
    game.setup()
    return game


def main():
    game = setup_game()
    arcade.run()


if __name__ == "__main__":
    main()
