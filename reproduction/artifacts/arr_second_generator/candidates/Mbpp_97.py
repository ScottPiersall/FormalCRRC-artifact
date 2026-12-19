def frequency_lists(list1):
    """
    This function takes a list of lists as input, flattens it, and returns a dictionary with the frequency of each element.

    Args:
        list1 (list): A list of lists.

    Returns:
        dict: A dictionary where keys are the elements from the list and values are their frequencies.
    """
    # Import the required standard library module 'collections' for Counter class
    from collections import Counter

    # Flatten the list of lists using a list comprehension
    flattened_list = [element for sublist in list1 for element in sublist]

    # Use the Counter class from the collections module to count the frequency of each element
    frequency_dict = Counter(flattened_list)

    return frequency_dict

# Test the function
assert frequency_lists([[1, 2, 3, 2], [4, 5, 6, 2], [7, 8, 9, 5]]) == {1: 1, 2: 3, 3: 1, 4: 1, 5: 2, 6: 1, 7: 1, 8: 1, 9: 1}
