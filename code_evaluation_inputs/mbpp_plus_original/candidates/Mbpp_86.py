from math import sqrt, floor

def centered_hexagonal_number(n):
    # Calculate the radius of the circle for the nth centered hexagonal number
    r = 2 * n * (2 * n - 1)

    # Calculate the side length of the regular hexagon
    s = 2 * sqrt(3) * r

    # Calculate the number of points inside the circle (hexagonal number)
    return (6 * n * n + 9 * n) // 2

assert centered_hexagonal_number(10) == 271
