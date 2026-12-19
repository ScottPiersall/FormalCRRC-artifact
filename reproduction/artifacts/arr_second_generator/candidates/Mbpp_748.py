def capital_words_spaces(str1):
    """
    This function inserts spaces between words starting with capital letters in a given string.
    
    Parameters:
    str1 (str): The input string.
    
    Returns:
    str: The modified string with spaces between words starting with capital letters.
    """
    result = ''
    for char in str1:
        if char.isupper() and result and not result[-1].isupper():
            result += ' '
        result += char
    return result

# Test cases
assert capital_words_spaces("Python") == 'Python'
assert capital_words_spaces("HelloWorld") == 'Hello World'
assert capital_words_spaces("thisIsATest") == 'this Is A Test'
