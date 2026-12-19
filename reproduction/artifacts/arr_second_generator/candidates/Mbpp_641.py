def is_nonagonal(n):
    """
    Calculate the nth nonagonal number.

    The nth nonagonal number is the sum of the first n nonagonal numbers.
    A nonagonal number is a figurate number that represents a triangle
    with n rows, where each row has one more dot than the previous row.

    Args:
        n (int): The position of the nonagonal number to calculate.

    Returns:
        int: The nth nonagonal number.

    Example:
        >>> is_nonagonal(10)
        325
    """
    def nonagonal(k):
        """
        Calculate the kth nonagonal number.

        The kth nonagonal number is given by the formula (k*(k-1) + 1)/2.

        Args:
            k (int): The position of the nonagonal number to calculate.

        Returns:
            int: The kth nonagonal number.
        """
        return (k * (k - 1) + 1) // 2

    # Calculate the nth nonagonal number by summing the first n nonagonal numbers
    return sum(nonagonal(k) for k in range(1, n + 1))

# Test the function
assert is_nonagonal(10) == 325
