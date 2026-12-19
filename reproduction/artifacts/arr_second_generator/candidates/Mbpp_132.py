def tup_string(tup1):
    """
    This function takes a tuple as input and returns a string.
    It removes duplicate characters and sorts the characters in ascending order.
    
    Parameters:
    tup1 (tuple): The input tuple.
    
    Returns:
    str: A string containing unique characters from the input tuple, sorted in ascending order.
    """
    # Convert the tuple to a set to remove duplicates
    unique_chars = set(tup1)
    
    # Convert the set back to a list and sort it
    sorted_chars = sorted(list(unique_chars))
    
    # Join the sorted characters into a string
    result = ''.join(sorted_chars)
    
    return result

# Test the function
assert tup_string(('e', 'x', 'e', 'r', 'c', 'i', 's', 'e', 's')) == "exceris"
# Note: The expected output is "exceris" because 'e' appears multiple times in the input tuple.
