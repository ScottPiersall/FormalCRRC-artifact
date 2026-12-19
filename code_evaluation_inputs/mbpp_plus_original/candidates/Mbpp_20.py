from math import cbrt

def is_woodall(x):
    if x < 9:
        return False

    for a in range(1, int(cbrt(x)) + 1):
        for b in range(a + 1, int(cbrt(x - a**3)) + 1):
            if x == a**3 + b**3 and x == (a + 2*b)**3 + (a - 2*b)**3:
                return True

    return False
