from math import sqrt

def largest_divisor(n: int) -> int:
    """ For a given number n, find the largest number that divides n evenly, smaller than n
    >>> largest_divisor(15)
    5
    """

    # Check for special cases: prime numbers and perfect squares
    if n <= 3:
        return n
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3

    # Calculate the square root of the number to optimize the search
    sqrt_n = int(sqrt(n)) + 1

    # Iterate from the square root down to 1
    for i in range(sqrt_n, 0, -1):
        if n % i == 0:
            return i

    # If no divisors are found, return 1
    return 1
