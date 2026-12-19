def tuple_str_int(test_str):
    """
    This function takes a string representation of a tuple as input, 
    removes the parentheses, splits the string into individual elements, 
    converts each element to an integer, and returns the resulting tuple.

    Args:
        test_str (str): A string representation of a tuple.

    Returns:
        tuple: A tuple of integers.
    """
    # Remove the parentheses from the input string
    test_str = test_str.strip('()')
    
    # Split the string into individual elements
    elements = test_str.split(', ')
    
    # Convert each element to an integer and return the resulting tuple
    return tuple(int(element) for element in elements)

# Test the function
assert tuple_str_int("(7, 8, 9)") == (7, 8, 9)
