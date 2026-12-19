def is_Monotonic(A):
    """
    Checks whether the given array is monotonic or not.

    An array is monotonic if it is either monotonically increasing or monotonically decreasing.

    Args:
        A (list): The input array.

    Returns:
        bool: True if the array is monotonic, False otherwise.
    """
    increasing = decreasing = True

    for i in range(len(A) - 1):
        if A[i] < A[i + 1]:
            decreasing = False
        if A[i] > A[i + 1]:
            increasing = False

    return increasing or decreasing


# Test cases
assert is_Monotonic([6, 5, 4, 4])
assert is_Monotonic([1, 2, 2, 3])
assert is_Monotonic([3, 3, 3, 3])
assert not is_Monotonic([6, 5, 4, 3])
assert not is_Monotonic([1, 3, 2, 4])
