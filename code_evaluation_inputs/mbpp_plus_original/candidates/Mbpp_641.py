from math import sqrt

def is_nonagonal(n):
    if not isinstance(n, int) or n <= 0:
        return False

    root3 = sqrt(3)
    a = int(round(root3 * (n ** 2 - n) / 2))
    d = int(round(root3 * (2 * n - 1)))

    return (n * (3 * a + 2 * d)) / 2 == n
