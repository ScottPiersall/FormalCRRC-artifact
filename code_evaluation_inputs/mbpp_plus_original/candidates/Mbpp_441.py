from math import pow

def surfacearea_cube(l):
    side_length = l
    surface_area = 6 * pow(side_length, 2)
    return surface_area

assert surfacearea_cube(5) == 150
