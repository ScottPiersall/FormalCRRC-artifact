from math import sqrt

def is_num_decagonal(n):
    if not isinstance(n, int) or n < 1:
        return False

    decagonal_number = 10 * n ** 2 - 9 * n + 4
    if sqrt(decagonal_number ** 2 - 100 * n ** 3 + 135 * n ** 2 - 60 * n + 25) % 1 == 0:
        return True
    else:
        return False

# Test the function
assert is_num_decagonal(3) == True
