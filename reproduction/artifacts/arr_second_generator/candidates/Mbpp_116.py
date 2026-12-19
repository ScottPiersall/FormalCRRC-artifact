def tuple_to_int(nums):
    """
    Convert a tuple of positive integers into a single integer.

    Args:
        nums (tuple): A tuple of positive integers.

    Returns:
        int: A single integer formed by concatenating the elements of the input tuple.

    Raises:
        ValueError: If the input tuple contains non-positive integers.
    """
    if not all(isinstance(num, int) and num > 0 for num in nums):
        raise ValueError("Input tuple must contain only positive integers.")
    
    # Use a generator expression to convert each integer in the tuple to a string
    # and then use the join method to concatenate these strings into a single string
    # Finally, use the int function to convert this string back into an integer
    return int(''.join(map(str, nums)))

# Test the function
assert tuple_to_int((1,2,3)) == 123
