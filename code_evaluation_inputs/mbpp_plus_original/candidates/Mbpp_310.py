import re

def string_to_tuple(str1):
    # Remove whitespace characters from the string
    no_whitespace = re.sub(r'\s', '', str1)
    # Convert the string to a tuple of characters
    tuple_of_chars = tuple(no_whitespace)
    return tuple_of_chars

# Test the function
assert string_to_tuple("python 3.0") == ('p', 'y', 't', 'h', 'o', 'n', '3', '.')
