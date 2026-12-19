from functools import (wraps)

def left_rotate(n, d):
    """
    Rotate left bits of a given number by d bits.
    We assume that the number is 32 bit.
    """
    assert 0 <= d <= 32, "d must be between 0 and 32"

    def rotate(n, d):
        mask = (1 << d) - 1
        shifted = n << d
        return (shifted & (1 << 32) - 1) | (n >> (32 - d))

    @wraps(rotate)
    def left_rotate_wrapper(n, d):
        if n < 0:
            n = ~n
        return rotate(n, d) & ((1 << 32) - 1)

    return left_rotate_wrapper

# Test the function
assert left_rotate(16, 2) == 64
