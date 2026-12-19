def even_position(nums):
    """
    This function checks whether every even index in a given list contains even numbers.

    Args:
        nums (list): A list of integers.

    Returns:
        bool: True if every even index contains even numbers, False otherwise.
    """
    for i in range(len(nums)):
        # Check if the index is even
        if i % 2 == 0:
            # Check if the number at the even index is even
            if nums[i] % 2 != 0:
                return False
    return True

# Test the function
assert not even_position([3,2,1])
assert even_position([2,4,6])
assert even_position([2,4,6,8])
assert even_position([2,4,6,8,10])
