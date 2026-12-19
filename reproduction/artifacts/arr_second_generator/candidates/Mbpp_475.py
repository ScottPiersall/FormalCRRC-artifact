def sort_counter(dict1):
    """
    Sorts a dictionary by its values in descending order.

    Args:
        dict1 (dict): The input dictionary.

    Returns:
        list: A list of tuples, where each tuple contains a key-value pair from the dictionary, sorted by value in descending order.
    """
    return sorted(dict1.items(), key=lambda x: x[1], reverse=True)

# Test the function
assert sort_counter({'Math':81, 'Physics':83, 'Chemistry':87})==[('Chemistry', 87), ('Physics', 83), ('Math', 81)]
