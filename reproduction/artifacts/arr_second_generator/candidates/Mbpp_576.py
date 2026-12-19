def is_Sub_Array(A, B):
    """
    Checks if list B is a sublist of list A.
    
    Args:
    A (list): The main list.
    B (list): The list to check.
    
    Returns:
    bool: True if B is a sublist of A, False otherwise.
    """
    # Initialize two pointers, one for each list
    i, j = 0, 0
    
    # Traverse list A
    while i < len(A) and j < len(B):
        # If the current elements match, move to the next element in B
        if A[i] == B[j]:
            j += 1
        # Move to the next element in A
        i += 1
    
    # If we've traversed the entire list B, it's a sublist of A
    return j == len(B)

# Test cases
assert not is_Sub_Array([1,4,3,5],[1,2])
assert is_Sub_Array([1,2,3,4],[1,2])
assert is_Sub_Array([1,2,3,4],[1])
assert is_Sub_Array([1,2,3,4],[])
