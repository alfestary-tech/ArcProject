import arcade


class Builder:
    # Создаёт список для хранения координат построенных объектов.
    def __init__(self):
        self.list_buildings = []

    # Рисует фигуру и сохраняет пару её углов в списке построек.
    def build(
        self,
        first_x=None,
        first_y=None,
        second_x=None,
        second_y=None,
        figure=None,
        color=None,
        radius=None,
        outline=False,
        line_size=None,
    ):
        if figure == "line":
            arcade.draw_line(
                first_x, first_y, second_x, second_y, color, line_size
            )
        elif figure == "rect":
            med_x = (first_x + second_x) / 2
            med_y = (first_y + second_y) / 2
            width = abs(first_x - second_x)
            height = abs(first_y - second_y)
            if not outline:
                arcade.draw_rect_filled(
                    arcade.rect.XYWH(med_x, med_y, width, height), color
                )
            else:
                arcade.draw_rect_outline(
                    arcade.rect.XYWH(med_x, med_y, width, height),
                    color,
                    line_size,
                )
        elif figure == "circle":
            med_x = (first_x + second_x) / 2
            med_y = (first_y + second_y) / 2
            if abs(first_x - second_x) >= abs(first_y - second_y):
                radius = abs(first_y - second_y)
            else:
                abs(first_x - second_x)

            if not outline:
                arcade.draw_circle_filled(med_x, med_y, radius, color)
            else:
                arcade.draw_circle_outline(
                    med_x, med_y, radius, color, line_size
                )

        self.list_buildings.append(((first_x, first_y), (second_x, second_y)))

    # Возвращает все постройки для проверки столкновений.
    def check_up_grans(self, coords):
        return self.list_buildings
