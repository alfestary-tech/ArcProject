import arcade

from settings import ASSETS


BACKGROUND = f"{ASSETS}/maps/ruins.png"
STONE = (20, 33, 48)
GOLD = (255, 202, 97)

# Центр X, высота верхней грани, ширина в окне 1280 × 720.
PLATFORMS = (
    (270, 90, 150),
    (430, 170, 114),
    (660, 110, 96),
    (870, 190, 130),
    (1060, 255, 92),
    (1210, 375, 120),
    (990, 475, 126),
    (770, 413, 94),
    (540, 513, 100),
    (310, 455, 134),
    (105, 550, 170),
)


def build_parkour(builder, width, height=720):
    for center, top, span in PLATFORMS:
        left = (center - span / 2) * width / 1280
        right = (center + span / 2) * width / 1280
        y = top * height / 720
        builder.build(left, y - 18, right, y, figure="rect", color=STONE)


def platform_center(platform):
    (left, _), (right, top) = platform
    return (left + right) / 2, top


class Level:
    def __init__(self, builder, width, height):
        self.background = arcade.load_texture(BACKGROUND)
        self.bounds = arcade.rect.LBWH(0, 0, width, height)
        build_parkour(builder, width, height)
        self.platforms = builder.list_buildings
        self.shards = set()
        for index in (1, 5, 8):
            x, y = platform_center(self.platforms[index])
            self.shards.add((x, y + 30))
        self.exit_x, self.exit_y = platform_center(self.platforms[-1])
        self.complete = False

    def update(self, player):
        for shard in self.shards.copy():
            if player.hitbox.contains(*shard):
                self.shards.remove(shard)

        if not self.shards and player.hitbox.contains(self.exit_x, self.exit_y):
            self.complete = True

    def draw(self):
        arcade.draw_texture_rect(self.background, self.bounds)
        arcade.draw_rect_filled(self.bounds, (4, 12, 32, 75))
        for (left, bottom), (right, top) in self.platforms:
            rect = arcade.rect.LRBT(left, right, bottom, top)
            arcade.draw_rect_filled(rect, STONE)
            arcade.draw_line(left, top - 2, right, top - 2, (160, 222, 209), 4)
            for x in (left + 9, right - 9):
                arcade.draw_circle_filled(x, bottom + 7, 2, GOLD)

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
