import math

def next_power_of_2(n):
    """
    Returns the smallest power of 2 greater than or equal to n.

    Args:
        n (int): The input number.

    Returns:
        int: The smallest power of 2 greater than or equal to n.
    """
    if n <= 0:
        return 1
    return 2 ** math.ceil(math.log2(n))

# Test cases
assert next_power_of_2(0) == 1
assert next_power_of_2(1) == 2
assert next_power_of_2(2) == 4
assert next_power_of_2(3) == 4
assert next_power_of_2(4) == 4
assert next_power_of_2(5) == 8
