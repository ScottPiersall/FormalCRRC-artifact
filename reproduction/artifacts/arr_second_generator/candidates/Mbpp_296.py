def get_Inv_Count(arr):
    """
    This function counts the number of inversions in a given array.
    
    An inversion is a pair of elements in the array where the first element is greater than the second element.
    
    The function uses the merge sort algorithm to count the inversions.
    
    Parameters:
    arr (list): The input array.
    
    Returns:
    int: The number of inversions in the array.
    """
    if len(arr) <= 1:
        return 0
    
    mid = len(arr) // 2
    left = arr[:mid]
    right = arr[mid:]
    
    left_inv = get_Inv_Count(left)
    right_inv = get_Inv_Count(right)
    
    merged_inv = merge_and_count(arr, left, right)
    
    return left_inv + right_inv + merged_inv


def merge_and_count(arr, left, right):
    """
    This function merges two sorted arrays and counts the number of inversions.
    
    Parameters:
    arr (list): The original array.
    left (list): The first sorted array.
    right (list): The second sorted array.
    
    Returns:
    int: The number of inversions.
    """
    i = j = inv_count = 0
    k = 0
    
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            arr[k] = left[i]
            i += 1
        else:
            arr[k] = right[j]
            inv_count += len(left) - i
            j += 1
        k += 1
    
    while i < len(left):
        arr[k] = left[i]
        i += 1
        k += 1
    
    while j < len(right):
        arr[k] = right[j]
        j += 1
        k += 1
    
    return inv_count


# Test the function
assert get_Inv_Count([1, 20, 6, 4, 5]) == 5
