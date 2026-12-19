def extract_nth_element(list1, n):
    """
    This function extracts the nth element from a given list of tuples.
    
    Args:
        list1 (list): A list of tuples.
        n (int): The index of the element to be extracted.
    
    Returns:
        list: A list containing the nth element from each tuple in the input list.
    """
    
    # Check if the input list is empty
    if not list1:
        return []
    
    # Check if n is within the valid range
    if n < 0 or n >= len(list1[0]):
        raise ValueError("n is out of range")
    
    # Use list comprehension to extract the nth element from each tuple
    return [t[n] for t in list1]

# Test the function
assert extract_nth_element([('Greyson Fulton', 98, 99), ('Brady Kent', 97, 96), ('Wyatt Knott', 91, 94), ('Beau Turnbull', 94, 98)], 0) == ['Greyson Fulton', 'Brady Kent', 'Wyatt Knott', 'Beau Turnbull']
