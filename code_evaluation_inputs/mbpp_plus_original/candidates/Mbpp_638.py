import math

def wind_chill(v, t):
    if v <= 0 or t >= 10:
        return None

    k = 35.74 + 0.6215 * t - 35.75 * v**0.16 + 0.4275 * t * v**0.16
    return math.floor(k)

assert wind_chill(120, 35) == 40
