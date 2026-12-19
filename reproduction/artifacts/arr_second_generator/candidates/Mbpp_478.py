def remove_lowercase(str1):
    """
    This function removes all lowercase substrings from a given string.
    
    Parameters:
    str1 (str): The input string.
    
    Returns:
    tuple: A tuple containing the modified string and the removed lowercase substrings.
    """
    result = ""
    removed = ""
    i = 0
    while i < len(str1):
        if str1[i].isupper():
            result += str1[i]
        else:
            removed += str1[i]
        i += 1
    return result, removed

# Test the function
assert remove_lowercase("PYTHon") == ('PYTH', 'on')
