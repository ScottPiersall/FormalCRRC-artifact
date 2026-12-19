def extract_even(test_tuple):
    """
    This function removes uneven elements from a nested mixed tuple.
    
    Args:
        test_tuple (tuple): A nested mixed tuple containing integers.
    
    Returns:
        tuple: A new tuple with only the even elements from the input tuple.
    """
    
    # Initialize an empty list to store even elements
    even_elements = []
    
    # Iterate over each element in the input tuple
    for element in test_tuple:
        # Check if the element is a tuple
        if isinstance(element, tuple):
            # Recursively call the function on the sub-tuple
            even_sub_tuple = extract_even(element)
            # If the sub-tuple is not empty, add it to the list of even elements
            if even_sub_tuple:
                even_elements.append(even_sub_tuple)
        # Check if the element is an integer
        elif isinstance(element, int):
            # If the element is even, add it to the list of even elements
            if element % 2 == 0:
                even_elements.append(element)
    
    # Convert the list of even elements to a tuple and return it
    return tuple(even_elements)


# Test the function
assert extract_even((4, 5, (7, 6, (2, 4)), 6, 8)) == (4, (6, (2, 4)), 6, 8)
