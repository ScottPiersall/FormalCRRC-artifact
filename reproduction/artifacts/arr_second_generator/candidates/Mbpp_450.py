def extract_string(str_list, length):
    """
    Extract strings of specified length from a given list of string values.

    Args:
        str_list (list): A list of string values.
        length (int): The length of strings to be extracted.

    Returns:
        list: A list of strings with the specified length.
    """
    return [s for s in str_list if len(s) == length]

# Test the function
assert extract_string(['Python', 'list', 'exercises', 'practice', 'solution'], 8) == ['practice', 'solution']
