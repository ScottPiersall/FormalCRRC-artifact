def string_to_list(string):
    """
    This function takes a string as input and returns a list of strings split on the space character.

    Args:
        string (str): The input string to be split.

    Returns:
        list: A list of strings split from the input string.
    """
    # Import the required standard library module
    import re

    # Use the split() function to split the string into a list of strings
    # The split() function splits a string into a list where each word is a list item
    # By default, it separates the words by spaces
    list_of_strings = re.split(r'\s+', string)

    # Return the list of strings
    return list_of_strings

# Test the function
assert string_to_list("python programming") == ['python', 'programming']
