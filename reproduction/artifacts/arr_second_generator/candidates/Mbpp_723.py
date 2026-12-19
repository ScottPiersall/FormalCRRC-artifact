def count_same_pair(nums1, nums2):
    """
    This function counts the number of indices where two input lists have the same values.

    Args:
        nums1 (list): The first list of numbers.
        nums2 (list): The second list of numbers.

    Returns:
        int: The number of indices where the lists have the same values.

    Raises:
        ValueError: If the input lists are not of the same length.
    """
    if len(nums1) != len(nums2):
        raise ValueError("Input lists must be of the same length")

    count = 0
    for i in range(len(nums1)):
        if nums1[i] == nums2[i]:
            count += 1

    return count

# Test the function
assert count_same_pair([1, 2, 3, 4, 5, 6, 7, 8], [2, 2, 3, 1, 2, 6, 7, 9]) == 4
