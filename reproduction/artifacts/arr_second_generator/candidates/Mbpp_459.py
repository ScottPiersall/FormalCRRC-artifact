def remove_uppercase(str1):
    """
    This function removes uppercase substrings from a given string.
    
    Parameters:
    str1 (str): The input string.
    
    Returns:
    str: The string with all uppercase substrings removed.
    """
    result = ''
    current_substring = ''
    
    for char in str1:
        if char.isupper():
            if current_substring:
                result += current_substring
                current_substring = ''
        else:
            current_substring += char
    
    if current_substring:
        result += current_substring
    
    return result

# Test the function
assert remove_uppercase('cAstyoUrFavoRitETVshoWs') == 'cstyoravoitshos'
