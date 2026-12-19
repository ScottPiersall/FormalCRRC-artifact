def sort_sublists(input_list):
    """
    Sort each sublist of strings in a given list of lists.

    Args:
        input_list (list): A list of lists containing strings.

    Returns:
        list: A list of lists with each sublist sorted in ascending order.
    """
    return [sorted(sublist) for sublist in input_list]

# Test the function
assert sort_sublists((["green", "orange"], ["black", "white"], ["white", "black", "orange"]))==[['green', 'orange'], ['black', 'white'], ['black', 'orange', 'white']]
