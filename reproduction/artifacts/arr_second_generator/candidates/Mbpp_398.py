def sum_of_digits(nums):
    """
    This function calculates the sum of digits of each number in a given list.

    Args:
        nums (list): A list of integers.

    Returns:
        int: The sum of digits of each number in the list.
    """
    return sum(sum(int(digit) for digit in str(num)) for num in nums)

# Test the function
assert sum_of_digits([10, 2, 56]) == 14
