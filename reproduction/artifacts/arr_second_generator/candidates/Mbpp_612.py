def merge(lst):
    """
    This function takes a list of lists, where each sublist has two elements, 
    and returns a list of two lists where the first list has the first element 
    of each sublist and the second one has the second.

    Args:
        lst (list): A list of lists, where each sublist has two elements.

    Returns:
        list: A list of two lists where the first list has the first element 
              of each sublist and the second one has the second.
    """
    # Check if the input list is empty
    if not lst:
        return [[]]

    # Use list comprehension to create two lists, one for the first elements and one for the second elements
    first_elements = [sublist[0] for sublist in lst]
    second_elements = [sublist[1] for sublist in lst]

    # Return the two lists
    return [first_elements, second_elements]

# Test the function
assert merge([['x', 'y'], ['a', 'b'], ['m', 'n']]) == [['x', 'a', 'm'], ['y', 'b', 'n']]
