def number_of_substrings(str1):
    """
    This function counts the number of non-empty substrings of a given string.
    
    Args:
        str1 (str): The input string.
    
    Returns:
        int: The number of non-empty substrings.
    """
    count = 0
    for i in range(len(str1)):
        for j in range(i + 1, len(str1) + 1):
            count += 1
    return count

# Test the function
assert number_of_substrings("abc") == 6
