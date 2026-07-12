import random as rnd


def generate_random(
    min_: float,
    max_: float,
):
    duration = rnd.uniform(min_, max_)
    return duration
