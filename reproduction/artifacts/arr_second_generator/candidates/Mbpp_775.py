def odd_position(nums):
    """
    This function checks whether every odd index in a given list contains an odd number.

    Args:
        nums (list): A list of integers.

    Returns:
        bool: True if every odd index contains an odd number, False otherwise.
    """
    for i in range(1, len(nums), 2):  # Iterate over odd indices
        if nums[i] % 2 == 0:  # Check if the number at the current index is even
            return False  # If the number is even, return False
    return True  # If the loop completes without finding an even number, return True

# Test the function
assert odd_position([2, 1, 4, 3, 6, 7, 6, 3])
