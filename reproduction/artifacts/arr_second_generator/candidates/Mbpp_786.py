def right_insertion(a, x):
    """
    Locate the right insertion point for a specified value in sorted order.

    Args:
        a (list): A sorted list of elements.
        x (int): The value to be inserted.

    Returns:
        int: The index at which the value should be inserted to maintain sorted order.
    """
    left, right = 0, len(a)
    while left < right:
        mid = (left + right) // 2
        if a[mid] < x:
            left = mid + 1
        else:
            right = mid
    return left

# Test the function
assert right_insertion([1,2,4,5],6) == 4
assert right_insertion([1,2,4,5],3) == 2
assert right_insertion([1,2,4,5],1) == 0
assert right_insertion([1,2,4,5],5) == 4
assert right_insertion([1,2,4,5],0) == 0
