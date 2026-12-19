def count_occurance(s):
    """
    This function counts the number of occurrences of the string 'std' in a given string.

    Args:
        s (str): The input string.

    Returns:
        int: The number of occurrences of 'std' in the string.
    """
    return s.count('std')

# Test the function
assert count_occurance("letstdlenstdporstd") == 3
