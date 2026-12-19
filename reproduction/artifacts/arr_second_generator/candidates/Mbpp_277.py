def dict_filter(dict1, n):
    """
    This function filters a dictionary to only include entries with values greater than or equal to n.

    Args:
        dict1 (dict): The input dictionary.
        n (int): The minimum value for a dictionary entry to be included.

    Returns:
        dict: A new dictionary with only the entries from dict1 that have values greater than or equal to n.
    """
    return {key: value for key, value in dict1.items() if value >= n}

# Test the function
assert dict_filter({'Cierra Vega': 175, 'Alden Cantrell': 180, 'Kierra Gentry': 165, 'Pierre Cox': 190}, 170) == {'Cierra Vega': 175, 'Alden Cantrell': 180, 'Pierre Cox': 190}
