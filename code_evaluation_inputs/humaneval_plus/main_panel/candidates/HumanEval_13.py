from functools import reduce

def greatest_common_divisor(a: int, b: int) -> int:
    """ Return a greatest common divisor of two integers a and b
    >>> greatest_common_divisor(3, 5)
    1
    >>> greatest_common_divisor(25, 15)
    5
    """
    return reduce((lambda x, y: x % y and y or x), range(1, min(a, b) + 1), min(a, b))
