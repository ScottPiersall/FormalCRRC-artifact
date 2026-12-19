def tuple_intersection(test_list1, test_list2):
    """
    This function finds the tuple intersection of elements in the given tuple list irrespective of their order.

    Args:
        test_list1 (list): The first list of tuples.
        test_list2 (list): The second list of tuples.

    Returns:
        set: A set of tuples that are common in both input lists.
    """
    # Convert the lists of tuples to sets of tuples for efficient lookups
    set1 = set(test_list1)
    set2 = set(test_list2)

    # Use set intersection to find the common tuples
    intersection = set1.intersection(set2)

    return intersection

# Test the function
assert tuple_intersection([(3, 4), (5, 6), (9, 10), (4, 5)], [(5, 4), (3, 4), (6, 5), (9, 11)]) == {(4, 5), (3, 4), (5, 6)}
