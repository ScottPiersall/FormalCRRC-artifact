def is_octagonal(n):
    """
    Calculate the nth octagonal number.

    The nth octagonal number is given by the formula: n*(3n-1)
    """
    return n * (3 * n - 1)


# Test the function
assert is_octagonal(5) == 65
print("All tests passed.")
