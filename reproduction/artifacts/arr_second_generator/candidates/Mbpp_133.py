def sum_negativenum(nums):
    """
    This function calculates the sum of the negative numbers in a given list of numbers.

    Args:
        nums (list): A list of numbers.

    Returns:
        int: The sum of the negative numbers in the list.

    Raises:
        TypeError: If the input is not a list.
        ValueError: If the list contains non-numeric values.
    """
    if not isinstance(nums, list):
        raise TypeError("Input must be a list.")
    if not all(isinstance(num, (int, float)) for num in nums):
        raise ValueError("List must contain only numbers.")

    return sum(num for num in nums if num < 0)


# Test the function
assert sum_negativenum([2, 4, -6, -9, 11, -12, 14, -5, 17]) == -32
