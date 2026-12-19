def remove_kth_element(list1, k):
    """
    This function takes a list and returns a list with the same elements, 
    but the k'th element removed. If the list has less than k elements, 
    it raises a ValueError.

    Args:
        list1 (list): The input list.
        k (int): The index of the element to be removed.

    Returns:
        list: The list with the k'th element removed.

    Raises:
        ValueError: If the list has less than k elements.
    """
    if k < 1 or k > len(list1):
        raise ValueError("k is out of range")
    return list1[:k-1] + list1[k:]

# Test the function
assert remove_kth_element([1,1,2,3,4,4,5,1],3)==[1, 1, 3, 4, 4, 5, 1]
