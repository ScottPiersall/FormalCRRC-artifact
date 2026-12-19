import math

def wind_chill(v, t):
    """
    Calculate the wind chill index given the wind velocity in km/h and a temperature in celsius.

    Args:
        v (float): Wind velocity in km/h.
        t (float): Temperature in celsius.

    Returns:
        int: Wind chill index rounded to the next integer.
    """
    if v == 0 or t >= 10:
        return math.ceil(t)
    else:
        return math.ceil(13.12 + 0.6215 * t - 11.37 * (v ** 0.16) + 0.3965 * t * (v ** 0.16))

# Test the function
assert wind_chill(120, 35) == 40
