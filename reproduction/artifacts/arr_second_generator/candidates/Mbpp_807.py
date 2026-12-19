def first_odd(nums):
    """
    This function finds the first odd number in a given list of numbers.

    Args:
        nums (list): A list of numbers.

    Returns:
        int: The first odd number in the list. If no odd number is found, returns None.

    Raises:
        TypeError: If the input is not a list.
    """
    if not isinstance(nums, list):
        raise TypeError("Input must be a list")

    for num in nums:
        if not isinstance(num, (int, float)):
            raise TypeError("All elements in the list must be numbers")
        if num % 2 != 0:
            return num

    return None

# Test cases
assert first_odd([1,3,5]) == 1
assert first_odd([2,4,6]) is None
assert first_odd([1,2,3,4,5]) == 1
assert first_odd([2,4,6,8,10]) is None
assert first_odd([]) is None
