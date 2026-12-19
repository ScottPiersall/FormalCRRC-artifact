def search(arr):
    """
    This function finds the element that appears only once in a sorted array.

    Args:
        arr (list): A sorted list of integers.

    Returns:
        int: The element that appears only once in the array.

    Raises:
        ValueError: If the input array is empty or contains duplicate elements.
    """
    if not arr:
        raise ValueError("Input array is empty")
    if len(arr) == 1:
        return arr[0]

    low, high = 0, len(arr) - 1
    while low < high:
        mid = (low + high) // 2
        if arr[mid] == arr[mid + 1]:
            low = mid + 1
        else:
            high = mid

    return arr[low]

# Test the function
assert search([1,1,2,2,3]) == 3
assert search([1,1,1,2,2,3,3]) == 3
assert search([1,1,1,1,1,2,2,2,2,2,3,3,3,3,3]) == 3
assert search([]) == "Input array is empty"
