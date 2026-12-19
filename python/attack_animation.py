"""Отрисовка замаха и выпада без перемещения игровых хитбоксов."""

from functools import cache
from math import cos, radians, sin

import arcade

from settings import ASSETS, PLAYER_SCALE


def smooth(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def attack_pose(time, windup, hit, end):
    """Доли замаха и выпада. Максимальный вылет совпадает с попаданием."""
    if time < windup:
        return smooth(time / windup), 0
    if time < hit:
        thrust = smooth((time - windup) / (hit - windup))
        return 1 - thrust, thrust
    return 0, 1 - smooth((time - hit) / (end - hit))


@cache
def hero_parts(side):
    sheet = arcade.load_texture(f"{ASSETS}/sprites/ash/source/parts.png")
    parts = {
        "mask": sheet.crop(60, 22, 320, 397),
        "body": sheet.crop(476, 42, 282, 362),
        "cape": sheet.crop(830, 48, 407, 350),
        "boot": sheet.crop(531, 614, 211, 205),
        "hand": sheet.crop(987, 450, 122, 361),
        "blade": sheet.crop(17, 995, 408, 113),
    }
    if side == "left":
        return {name: part.flip_left_right() for name, part in parts.items()}
    return parts


def draw_hero_attack(coord, side, wind, thrust, down=0):
    parts = hero_parts(side)
    direction = 1 if side == "right" else -1

    def point(x, y):
        return coord[0] + direction * x * PLAYER_SCALE, coord[1] + y * PLAYER_SCALE

    def part(name, x, y, width, height, angle=0):
        rect = arcade.rect.XYWH(
            *point(x, y), width * PLAYER_SCALE, height * PLAYER_SCALE
        )
        arcade.draw_texture_rect(parts[name], rect, angle=direction * angle)

    # Ноги остаются на опоре, корпус подаётся вперёд за клинком.
    lean = 7 * thrust - 3 * wind
    drop = 2 * wind + 3 * thrust + 3 * down
    part("cape", lean - 10, -1 + thrust + 6 * down, 23, 16,
         15 * thrust - 12 * wind + 30 * down)
    for foot in (-8, 8):
        arcade.draw_line(
            *point(lean + 2, -6 - drop), *point(foot, -17),
            (30, 21, 33), 2.4 * PLAYER_SCALE
        )
        part("boot", foot + 1, -17.5 + 2 * down, 7, 7)
    part("hand", lean - 3, -6 - drop, 4, 12, 45 + 28 * thrust)
    part("body", lean + 1, -4 - drop, 14, 17, lean * 1.5)
    part("mask", lean + 3, 10 - drop, 16, 20, lean * 1.8 - 5 + 20 * down)

    # Вращаем клинок вокруг рукояти, а не вокруг центра текстуры.
    hand_x = 10 + 13 * thrust + wind
    hand_y = -7 + 10 * wind + 7 * thrust - 5 * down
    angle = 33 - 111 * wind - 33 * thrust + 57 * down
    arcade.draw_line(
        *point(lean + 4, -2 - drop), *point(hand_x, hand_y),
        (31, 22, 35), 2.6 * PLAYER_SCALE
    )
    x = hand_x + 7.5 * cos(radians(angle))
    y = hand_y - 7.5 * sin(radians(angle))
    part("blade", x, y, 25, 7, angle)
