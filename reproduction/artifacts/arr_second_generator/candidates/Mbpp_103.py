import math

def eulerian_num(n, m):
    """
    Calculate the Eulerian number a(n, m).

    The Eulerian number a(n, m) is the number of ways to arrange n objects into m non-empty groups.

    Args:
        n (int): The number of objects.
        m (int): The number of non-empty groups.

    Returns:
        int: The Eulerian number a(n, m).
    """
    # Calculate the binomial coefficient using the math.comb function
    return math.comb(n + m - 1, m - 1)

# Test the function
assert eulerian_num(3, 1) == 4
