def replace_spaces(text):
    """
    Replace whitespaces with an underscore and vice versa in a given string.

    Args:
        text (str): The input string.

    Returns:
        str: The string with whitespaces replaced by underscores and vice versa.
    """
    return text.replace(' ', '_').replace('_', ' ')

# Test the function
assert replace_spaces('Jumanji The Jungle') == 'Jumanji_The_Jungle'
