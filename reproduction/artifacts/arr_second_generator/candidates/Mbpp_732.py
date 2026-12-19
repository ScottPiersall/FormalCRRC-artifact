def replace_specialchar(text):
    """
    Replace all occurrences of spaces, commas, or dots with a colon in a given text.

    Args:
        text (str): The input text.

    Returns:
        str: The text with spaces, commas, or dots replaced with a colon.
    """
    return text.replace(' ', ':').replace(',', ':').replace('.', ':')

# Test the function
assert replace_specialchar('Python language, Programming language.') == 'Python:language::Programming:language:'
