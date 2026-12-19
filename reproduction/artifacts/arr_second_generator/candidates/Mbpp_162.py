def sum_series(n):
    """
    Calculate the sum of the series (n - 2*i) from i=0 to n // 2.

    Args:
        n (int): The upper limit of the series.

    Returns:
        int: The sum of the series.
    """
    return sum(n - 2 * i for i in range(n // 2 + 1))

# Test the function
assert sum_series(6) == 12
