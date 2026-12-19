def snake_to_camel(word):
    """
    Convert a snake case string to camel case string.

    Args:
        word (str): The input string in snake case.

    Returns:
        str: The input string converted to camel case.

    Example:
        >>> snake_to_camel('python_program')
        'PythonProgram'
    """
    words = word.split('_')
    return words[0] + ''.join(word[0].upper() + word[1:].lower() for word in words[1:])

# Test the function
assert snake_to_camel('python_program') == 'PythonProgram'
