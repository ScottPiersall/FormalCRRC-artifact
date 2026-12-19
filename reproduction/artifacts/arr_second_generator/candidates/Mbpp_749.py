def sort_numeric_strings(nums_str):
    """
    Sorts a list of strings of numbers numerically.

    Args:
        nums_str (list): A list of strings of numbers.

    Returns:
        list: A list of numbers sorted numerically.
    """
    # Convert the list of strings to a list of integers
    nums_int = [int(num) for num in nums_str]
    
    # Sort the list of integers in ascending order
    nums_int.sort()
    
    # Return the sorted list of integers
    return nums_int

# Test the function
assert sort_numeric_strings( ['4','12','45','7','0','100','200','-12','-500'])==[-500, -12, 0, 4, 7, 12, 45, 100, 200]
