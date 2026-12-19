from string import ascii_lowercase as lowercase, ascii_uppercase as uppercase

def flip_case(string: str) -> str:
    """ For a given string, flip lowercase characters to uppercase and uppercase to lowercase.
    >>> flip_case('Hello')
    'hELLO'
    """
    result = ''
    for char in string:
        if char in lowercase:
            result += uppercase[lowercase.index(char)]
        elif char in uppercase:
            result += lowercase[uppercase.index(char)]
        else:
            result += char
    return result
