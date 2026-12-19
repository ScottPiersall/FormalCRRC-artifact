def index_minimum(test_list):
    """
    Returns the first value of the tuple with the smallest second value.

    Args:
        test_list (list): A list of tuples, where each tuple contains two values.

    Returns:
        The first value of the tuple with the smallest second value.

    Raises:
        ValueError: If the input list is empty.
    """
    if not test_list:
        raise ValueError("Input list is empty")

    return min(test_list, key=lambda x: x[1])[0]

# Test the function
assert index_minimum([('Rash', 143), ('Manjeet', 200), ('Varsha', 100)]) == 'Varsha'
