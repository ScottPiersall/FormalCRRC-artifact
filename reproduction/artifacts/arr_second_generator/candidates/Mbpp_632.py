def move_zero(num_list):
    """
    This function moves all zeroes to the end of the given list.
    
    Args:
        num_list (list): A list of integers.
    
    Returns:
        list: The input list with all zeroes moved to the end.
    """
    # Initialize two pointers, one at the beginning and one at the end of the list
    non_zero_ptr = 0
    zero_ptr = 0
    
    # Iterate through the list
    while zero_ptr < len(num_list):
        # If the current element is not zero, swap it with the element at the non_zero_ptr
        if num_list[zero_ptr] != 0:
            num_list[non_zero_ptr], num_list[zero_ptr] = num_list[zero_ptr], num_list[non_zero_ptr]
            non_zero_ptr += 1
        zero_ptr += 1
    
    return num_list

# Test the function
assert move_zero([1,0,2,0,3,4]) == [1,2,3,4,0,0]
