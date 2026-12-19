def jacobsthal_num(n):
    """
    Returns the nth Jacobsthal number.

    The Jacobsthal numbers are a sequence of numbers that are defined recursively as:
    J(0) = 0, J(1) = 1, J(n) = 2*J(n-1) + J(n-2)

    Args:
        n (int): The index of the Jacobsthal number to return.

    Returns:
        int: The nth Jacobsthal number.

    Raises:
        ValueError: If n is a negative integer.
    """
    if n < 0:
        raise ValueError("n must be a non-negative integer")

    if n == 0:
        return 0
    elif n == 1:
        return 1
    else:
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, 2 * b + a
        return b

# Test cases
assert jacobsthal_num(5) == 11
assert jacobsthal_num(0) == 0
assert jacobsthal_num(1) == 1
assert jacobsthal_num(10) == 171
assert jacobsthal_num(15) == 2731
