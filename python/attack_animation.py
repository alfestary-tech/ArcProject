"""Замах и выпад рыцаря."""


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
