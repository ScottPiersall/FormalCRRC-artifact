def filter_oddnumbers(nums):
    """
    This function filters out odd numbers from a given list of numbers.

    Args:
        nums (list): A list of integers.

    Returns:
        list: A list of odd numbers from the input list.
    """
    return [num for num in nums if num % 2 != 0]

# Test the function
assert filter_oddnumbers([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) == [1, 3, 5, 7, 9]
