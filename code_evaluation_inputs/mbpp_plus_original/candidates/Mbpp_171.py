from math import pi, sqrt

def perimeter_pentagon(a):
    side_length = a
    apothem = side_length * (1 - sqrt(20 / 25)) / 2
    perimeter = 5 * side_length + 5 * apothem
    return perimeter

assert perimeter_pentagon(5) == 25
