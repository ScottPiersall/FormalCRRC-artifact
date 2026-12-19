def remove_dirty_chars(string, second_string):
    """
    This function removes characters from the first string which are present in the second string.

    Args:
        string (str): The original string.
        second_string (str): The string containing characters to be removed.

    Returns:
        str: The string with characters from second_string removed.
    """
    # Convert the second string to a set for efficient lookups
    second_string_set = set(second_string)
    
    # Use a list comprehension to filter out characters from the first string
    # that are present in the second string
    filtered_string = [char for char in string if char not in second_string_set]
    
    # Join the filtered characters back into a string
    result = ''.join(filtered_string)
    
    return result

# Test the function
assert remove_dirty_chars("probasscurve", "pros") == 'bacuve'
