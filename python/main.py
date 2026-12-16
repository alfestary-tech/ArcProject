import arcade

from builder import Builder
from level import build_parkour
from player import Player


class MyGame(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        arcade.set_background_color(arcade.color.GRAY_ASPARAGUS)

    def setup(self):
        self.builder = Builder()
        self.player = Player(self.width, self.builder)
        self.player.coord[0] = self.width * 0.05
        build_parkour(self.builder, self.width)

    def on_draw(self):
        self.clear()
        for (x1, y1), (x2, y2) in self.builder.list_buildings:
            rect = arcade.rect.LBWH(
                min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)
            )
            arcade.draw_rect_filled(rect, arcade.color.GRAY)
        self.player.draw()

    def on_key_press(self, key, modifiers):
        self.player.on_key_press(key)

    def on_key_release(self, symbol, modifiers):
        self.player.on_key_release(symbol)

    def on_update(self, delta_time):
        self.player.update(self.width)


def setup_game(width=1000, height=600, title="Jump"):
    game = MyGame(width, height, title)
    game.setup()
    return game


def main():
    game = setup_game()
    arcade.run()


if __name__ == "__main__":
    main()
