from cmath import sqrt

def parabola_directrix(a, b, c):
    # Convert the parabola into vertex form
    if a > 0:
        # Parabola opens to the right
        k = -b / (2 * a)
        x = (-b + sqrt(b**2 - 4 * a * c)) / (2 * a)
        h = x - c / x
    else:
        # Parabola opens to the left
        k = -b / (2 * a)
        x = (-b - sqrt(b**2 - 4 * a * c)) / (2 * a)
        h = x - c / x

    # Return the directrix
    return -h

# Test the function
assert parabola_directrix(5, 3, 2) == -198
