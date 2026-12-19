def consecutive_duplicates(nums):
    """
    Removes consecutive duplicates from a given list.

    Args:
        nums (list): The input list.

    Returns:
        list: The list with consecutive duplicates removed.
    """
    if not nums:
        return []

    result = [nums[0]]
    for num in nums[1:]:
        if num != result[-1]:
            result.append(num)
    return result

# Test the function
assert consecutive_duplicates([0, 0, 1, 2, 3, 4, 4, 5, 6, 6, 6, 7, 8, 9, 4, 4]) == [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 4]
