def two_unique_nums(nums):
    """
    This function removes duplicate numbers from a given list.
    
    Args:
        nums (list): A list of numbers.
    
    Returns:
        list: A list of unique numbers.
    """
    # Convert the list to a set to remove duplicates, then convert it back to a list
    unique_nums = list(set(nums))
    
    # Sort the list in ascending order
    unique_nums.sort()
    
    return unique_nums

# Test the function
assert two_unique_nums([1,2,3,2,3,4,5]) == [1, 2, 3, 4, 5]
assert two_unique_nums([5,5,5,2,2,2,1,1,1]) == [1, 2, 5]
assert two_unique_nums([1,1,1,1,1]) == [1]
assert two_unique_nums([]) == []
