def count_divisors(n):
    """
    This function checks whether the count of divisors of a given number is even.

    Args:
        n (int): The number to check for even divisor count.

    Returns:
        bool: True if the count of divisors is even, False otherwise.
    """
    def get_divisors(num):
        """
        Helper function to get all divisors of a number.

        Args:
            num (int): The number to get divisors for.

        Returns:
            list: A list of all divisors of the number.
        """
        divisors = []
        for i in range(1, num + 1):
            if num % i == 0:
                divisors.append(i)
        return divisors

    divisors = get_divisors(n)
    return len(divisors) % 2 == 0

# Test the function
assert count_divisors(10)
