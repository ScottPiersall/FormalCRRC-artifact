def max_Abs_Diff(arr):
    """
    This function calculates the maximum absolute difference between any two elements in a given array.

    Args:
        arr (tuple): A tuple of integers.

    Returns:
        int: The maximum absolute difference between any two elements in the array.

    Raises:
        ValueError: If the input array has less than two elements.
    """
    if len(arr) < 2:
        raise ValueError("Input array must have at least two elements.")

    return max(abs(b - a) for a in arr for b in arr if a != b)

# Test the function
assert max_Abs_Diff((2, 1, 5, 3)) == 4
