def bell_number(n):
    """
    Calculate the nth Bell number, which represents the number of ways to partition a set of n elements.

    Args:
        n (int): The number of elements in the set.

    Returns:
        int: The nth Bell number.
    """
    if n == 0:
        return 1
    elif n < 0:
        raise ValueError("n must be a non-negative integer")
    else:
        # Initialize a list to store the Bell numbers
        bell_numbers = [0] * (n + 1)
        bell_numbers[0] = 1

        # Calculate the Bell numbers iteratively
        for i in range(1, n + 1):
            for j in range(i):
                bell_numbers[i] += bell_numbers[j] * bell_numbers[i - j - 1]

        return bell_numbers[n]

# Test the function
assert bell_number(2) == 2
