def catalan_number(num):
    """
    Returns the nth Catalan number.

    The Catalan numbers are a sequence of natural numbers that occur in various counting problems,
    often involving recursive structures.

    Args:
        num (int): The position of the Catalan number to be calculated.

    Returns:
        int: The nth Catalan number.

    Raises:
        ValueError: If num is a negative integer.
    """
    if num < 0:
        raise ValueError("num must be a non-negative integer")

    # Initialize a list to store the Catalan numbers
    catalan = [0] * (num + 1)
    catalan[0] = 1

    # Calculate the Catalan numbers using dynamic programming
    for i in range(1, num + 1):
        for j in range(i):
            catalan[i] += catalan[j] * catalan[i - j - 1]

    return catalan[num]

# Test the function
assert catalan_number(10) == 16796
