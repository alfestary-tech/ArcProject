import arcade


def build_parkour(builder, width):
    # Левая и правая границы в долях ширины окна, высота площадки в пикселях.
    platforms = (
        (0.16, 0.30, 80),
        (0.37, 0.48, 180),
        (0.54, 0.63, 135),
        (0.69, 0.78, 260),
        (0.86, 0.98, 365),
    )
    for left, right, top in platforms:
        builder.build(
            left * width,
            top - 16,
            right * width,
            top,
            figure="rect",
            color=arcade.color.GRAY,
        )
