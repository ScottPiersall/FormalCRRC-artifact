def left_insertion(a, x):
    """
    Locate the left insertion point for a specified value in sorted order.

    Args:
        a (list): A sorted list of elements.
        x (int): The value to be inserted.

    Returns:
        int: The index where the value should be inserted to maintain sorted order.
    """
    left, right = 0, len(a) - 1
    while left <= right:
        mid = (left + right) // 2
        if a[mid] < x:
            left = mid + 1
        else:
            right = mid - 1
    return left

# Test the function
assert left_insertion([1,2,4,5],6) == 4
assert left_insertion([1,3,5,7],2) == 1
assert left_insertion([1,3,5,7],0) == 0
assert left_insertion([1,3,5,7],8) == 4
