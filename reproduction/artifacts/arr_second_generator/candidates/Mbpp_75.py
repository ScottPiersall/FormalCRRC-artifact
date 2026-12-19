def find_tuples(test_list, k):
    """
    This function finds tuples in the given list where all elements are divisible by k.

    Args:
        test_list (list): A list of tuples.
        k (int): The divisor.

    Returns:
        list: A list of tuples where all elements are divisible by k.
    """
    return [t for t in test_list if all(i % k == 0 for i in t)]

# Test the function
assert find_tuples([(6, 24, 12), (7, 9, 6), (12, 18, 21)], 6) == [(6, 24, 12)]
