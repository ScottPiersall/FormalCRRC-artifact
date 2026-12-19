def split_two_parts(list1, L):
    """
    This function splits the given list into two parts where the length of the first part of the list is L.
    
    Args:
        list1 (list): The input list to be split.
        L (int): The length of the first part of the list.
    
    Returns:
        tuple: A tuple containing two lists. The first list has a length of L, and the second list contains the remaining elements.
    """
    # Check if L is greater than the length of the list
    if L > len(list1):
        raise ValueError("L cannot be greater than the length of the list")
    
    # Use list slicing to split the list into two parts
    # The first part will have a length of L, and the second part will contain the remaining elements
    return list1[:L], list1[L:]

# Test the function
assert split_two_parts([1,1,2,3,4,4,5,1],3)==([1, 1, 2], [3, 4, 4, 5, 1])
