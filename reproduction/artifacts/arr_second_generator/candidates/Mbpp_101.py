def kth_element(arr, k):
    """
    This function finds the kth element in the given array using 1-based indexing.

    Args:
        arr (list): The input array.
        k (int): The position of the element to be found (1-based indexing).

    Returns:
        int: The kth element in the array.

    Raises:
        ValueError: If k is less than 1 or greater than the length of the array.
    """
    if k < 1 or k > len(arr):
        raise ValueError("k is out of range")

    return arr[k - 1]

# Test the function
assert kth_element([12,3,5,7,19], 2) == 3
