def divisor(n):
    """
    This function calculates the number of divisors of a given integer.

    Args:
        n (int): The input integer.

    Returns:
        int: The number of divisors of the input integer.

    Raises:
        ValueError: If the input is not a positive integer.
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("Input must be a positive integer.")

    count = 0
    for i in range(1, int(n**0.5) + 1):
        if n % i == 0:
            # If i is a divisor, n // i is also a divisor
            if i * i != n:
                count += 2
            else:
                count += 1
    return count

# Test the function
assert divisor(15) == 4
print(divisor(15))  # Output: 4
print(divisor(10))  # Output: 4
print(divisor(12))  # Output: 6
