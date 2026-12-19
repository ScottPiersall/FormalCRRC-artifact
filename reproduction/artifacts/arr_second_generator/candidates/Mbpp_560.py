def union_elements(test_tup1, test_tup2):
    """
    This function finds the union of the elements of two given tuples and returns them in sorted order.

    Args:
        test_tup1 (tuple): The first tuple.
        test_tup2 (tuple): The second tuple.

    Returns:
        tuple: A tuple containing the union of the elements of the two input tuples, in sorted order.
    """
    # Combine the two tuples into one
    combined_tup = test_tup1 + test_tup2
    
    # Convert the combined tuple into a set to remove duplicates
    combined_set = set(combined_tup)
    
    # Convert the set back into a tuple and sort it
    union_tup = tuple(sorted(combined_set))
    
    return union_tup

# Test the function
assert union_elements((3, 4, 5, 6), (5, 7, 4, 10)) == (3, 4, 5, 6, 7, 10)
