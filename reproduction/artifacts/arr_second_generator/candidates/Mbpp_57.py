def find_Max_Num(arr):
    """
    This function takes a list of digits as input and returns the largest number that can be formed with these digits.
    
    The function first sorts the list in descending order. Then it joins the sorted list into a string and converts it back to an integer.
    
    Parameters:
    arr (list): A list of digits.
    
    Returns:
    int: The largest number that can be formed with the given list of digits.
    """
    
    # Check if the input is a list
    if not isinstance(arr, list):
        raise TypeError("Input must be a list.")
    
    # Check if all elements in the list are integers
    if not all(isinstance(x, int) for x in arr):
        raise TypeError("All elements in the list must be integers.")
    
    # Check if the list is empty
    if len(arr) == 0:
        raise ValueError("Input list cannot be empty.")
    
    # Check if the list contains duplicate zeros
    if len(arr) > 1 and arr.count(0) > 1:
        raise ValueError("Input list cannot contain duplicate zeros.")
    
    # Sort the list in descending order
    arr.sort(reverse=True)
    
    # Join the sorted list into a string
    num_str = ''.join(map(str, arr))
    
    # Convert the string back to an integer
    max_num = int(num_str)
    
    return max_num

# Test the function
assert find_Max_Num([1,2,3]) == 321
assert find_Max_Num([5, 0]) == 5
assert find_Max_Num([0, 0, 0]) == 0
assert find_Max_Num([9, 9, 9]) == 999
