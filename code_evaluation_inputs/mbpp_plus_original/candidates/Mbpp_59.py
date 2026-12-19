import math

def is_octagonal(n):
    sqrt_n = math.sqrt(n)
    if sqrt_n.is_integer():
        a_square = int(sqrt_n) ** 2
        diff = n - a_square
        sqrt_diff = math.sqrt(diff)
        if sqrt_diff.is_integer():
            return True
    return False

assert is_octagonal(5) == True
