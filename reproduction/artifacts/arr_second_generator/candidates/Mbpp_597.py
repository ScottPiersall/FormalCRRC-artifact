def find_kth(arr1, arr2, k):
    """
    Find the kth element from two sorted arrays.

    Args:
    arr1 (list): The first sorted array.
    arr2 (list): The second sorted array.
    k (int): The index of the element to find (1-indexed).

    Returns:
    int: The kth element from the two sorted arrays.

    Raises:
    ValueError: If k is less than 1 or greater than the total number of elements.
    """

    # Check if k is within the valid range
    total_elements = len(arr1) + len(arr2)
    if k < 1 or k > total_elements:
        raise ValueError("k is out of range")

    # Merge the two sorted arrays into one
    merged = []
    i, j = 0, 0
    while i < len(arr1) and j < len(arr2):
        if arr1[i] < arr2[j]:
            merged.append(arr1[i])
            i += 1
        else:
            merged.append(arr2[j])
            j += 1

    # Append any remaining elements from arr1
    while i < len(arr1):
        merged.append(arr1[i])
        i += 1

    # Append any remaining elements from arr2
    while j < len(arr2):
        merged.append(arr2[j])
        j += 1

    # Return the kth element (adjusting for 0-indexing)
    return merged[k - 1]

# Test the function
assert find_kth([2, 3, 6, 7, 9], [1, 4, 8, 10], 5) == 6
