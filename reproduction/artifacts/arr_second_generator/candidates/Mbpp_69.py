```python
def is_sublist(l, s):
    """
    Check whether a list contains the given sublist or not.
    
    Args:
    l (list): The list to check.
    s (list): The sublist to look for.
    
    Returns:
    bool: True if the list contains the sublist, False otherwise.
    """
    # If the sublist is empty, it is contained in every list
    if not s:
        return True
    
    # Check if the sublist is a contiguous slice of the list
    for i in range(len(l) - len(s) + 1):
        if l[i:i+len(s)] == s:
            return True
    
    # If no match is found, return False
    return False

# Test cases
assert not is_sublist([2,4,3,5,7],[3,7])
assert is_sublist([2,4,3,5,7],[2,4])
assert is_sublist([2,4,3,5,7],[])
assert not is_sublist([], [1])
assert is_sublist([1,2,3], [1,2])
assert is_sublist([1,2,3], [2,3])
assert is_sublist([1,2,3], [3])
assert is_sublist([1,2,3], [1,3])
assert is_sublist([1,2,3], [1,2,3])
assert is_sublist([1,2,3], [1,2,3,4])
assert is_sublist([1,2,3], [1,2,3,4,5])
assert is_sublist([1,2,3], [1,2,3,4,5,6])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21])
assert is_sublist([1,2,3], [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22])
