class HitBox:
    # Связывает хитбокс с координатами героя, его размерами и билдером.
    def __init__(self, coord, space, size, builder=None):
        self.builder = builder
        self.main_coords = coord
        self.space = space
        self.size = size
        self.self_coords = [[0, 0], [0, 0]]
        self.calculate_coords()

    # Пересчитывает верхний левый и нижний правый углы хитбокса.
    def calculate_coords(self):
        x, y = self.main_coords
        self.self_coords[0][:] = [
            x - self.get_left_gran(),
            y + self.get_up_gran(),
        ]
        self.self_coords[1][:] = [
            x + self.get_right_gran(),
            y - self.get_down_gran(),
        ]

    # Обновляет и возвращает координаты обоих углов хитбокса.
    def get_coords(self, coords=None):
        self.calculate_coords()
        return self.self_coords

    # Определяет, касается ли герой точки осколка или портала.
    def contains(self, x, y):
        """Проверяет, лежит ли точка внутри хитбокса или на его границе."""
        (left, top), (right, bottom) = self.get_coords()
        return left <= x <= right and bottom <= y <= top

    # Вычисляет допустимое смещение по X или Y с учётом препятствий.
    def allowed_step(self, axis, step, walls=None):
        """Ограничивает шаг до ближайшей стены. Стена задана двумя углами."""
        (left, top), (right, bottom) = self.get_coords()
        if walls is None:
            if self.builder is None:
                return step
            walls = self.builder.check_up_grans(self.main_coords)
        for (x1, y1), (x2, y2) in walls:
            x_min, x_max = sorted((x1, x2))
            y_min, y_max = sorted((y1, y2))
            if axis == 0:
                if top <= y_min or bottom >= y_max:
                    continue
                near, far, wall_min, wall_max = left, right, x_min, x_max
            else:
                if right <= x_min or left >= x_max:
                    continue
                near, far, wall_min, wall_max = bottom, top, y_min, y_max
            if step > 0 and far <= wall_min:
                step = min(step, wall_min - far)
            elif step < 0 and near >= wall_max:
                step = max(step, wall_max - near)
        return step

    # Возвращает расстояние от центра героя до левой грани.
    def get_left_gran(self):
        return self.space[0] / 2

    # Возвращает расстояние от центра героя до правой грани.
    def get_right_gran(self):
        return self.space[0] / 2

    # Возвращает расстояние от центра героя до нижней грани.
    def get_down_gran(self):
        return self.size[1] / 2

    # Возвращает расстояние от центра героя до верхней грани.
    def get_up_gran(self):
        return self.space[1] - (self.size[1] / 2)
