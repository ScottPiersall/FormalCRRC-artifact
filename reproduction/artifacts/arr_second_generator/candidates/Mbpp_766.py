def pair_wise(l1):
    """
    Returns a list of all pairs of consecutive items in a given list.
    
    Args:
        l1 (list): The input list.
    
    Returns:
        list: A list of tuples, where each tuple contains a pair of consecutive items from the input list.
    """
    return [(l1[i], l1[i+1]) for i in range(len(l1) - 1)]

# Test the function
assert pair_wise([1,1,2,3,3,4,4,5]) == [(1, 1), (1, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5)]
