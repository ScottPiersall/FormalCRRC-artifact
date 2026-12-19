def find_first_occurrence(A, x):
    """
    Find the index of the first occurrence of a given number in a sorted array.

    Args:
        A (list): A sorted list of numbers.
        x (int): The number to find.

    Returns:
        int: The index of the first occurrence of x in A. If x is not found, returns -1.
    """
    left, right = 0, len(A) - 1
    while left <= right:
        mid = (left + right) // 2
        if A[mid] < x:
            left = mid + 1
        else:
            right = mid - 1
    return left if left < len(A) and A[left] == x else -1

# Test the function
assert find_first_occurrence([2, 5, 5, 5, 6, 6, 8, 9, 9, 9], 5) == 1
assert find_first_occurrence([2, 5, 5, 5, 6, 6, 8, 9, 9, 9], 6) == 4
assert find_first_occurrence([2, 5, 5, 5, 6, 6, 8, 9, 9, 9], 9) == 7
assert find_first_occurrence([2, 5, 5, 5, 6, 6, 8, 9, 9, 9], 10) == -1
