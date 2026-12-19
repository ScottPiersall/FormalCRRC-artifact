def add_pairwise(test_tup):
    """
    This function takes a tuple as input and returns a new tuple where each element is the sum of the corresponding elements in the input tuple and its neighboring elements.

    Args:
        test_tup (tuple): The input tuple.

    Returns:
        tuple: A new tuple with pairwise additions.
    """
    # Check if the input is a tuple
    if not isinstance(test_tup, tuple):
        raise TypeError("Input must be a tuple")

    # Check if the tuple has at least two elements
    if len(test_tup) < 2:
        raise ValueError("Tuple must have at least two elements")

    # Use list comprehension to create a new list with pairwise additions
    # The first and last elements are not added to any other element, so they are left as is
    result = [test_tup[0]] + [test_tup[i] + test_tup[i-1] for i in range(1, len(test_tup)-1)] + [test_tup[-1]]

    # Convert the list back to a tuple and return it
    return tuple(result)


# Test the function
assert add_pairwise((1, 5, 7, 8, 10)) == (1, 6, 12, 15, 10)
