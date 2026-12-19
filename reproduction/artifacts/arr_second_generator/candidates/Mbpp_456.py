def reverse_string_list(stringlist):
    """
    This function takes a list of strings as input and returns a new list with each string reversed.

    Args:
        stringlist (list): A list of string values.

    Returns:
        list: A new list with each string from the input list reversed.
    """
    # Use a list comprehension to create a new list with each string reversed
    return [s[::-1] for s in stringlist]

# Test the function
assert reverse_string_list(['Red', 'Green', 'Blue', 'White', 'Black']) == ['deR', 'neerG', 'eulB', 'etihW', 'kcalB']
