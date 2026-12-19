def big_sum(nums):
    """
    This function calculates the sum of the largest and smallest value in a given array.

    Args:
        nums (list): A list of numbers.

    Returns:
        int: The sum of the largest and smallest value in the list.

    Raises:
        ValueError: If the input list is empty.
    """
    if not nums:
        raise ValueError("Input list is empty")

    return min(nums) + max(nums)

# Test the function
assert big_sum([1,2,3]) == 4
assert big_sum([10, 20, 30]) == 40
assert big_sum([-5, 0, 5]) == 0
