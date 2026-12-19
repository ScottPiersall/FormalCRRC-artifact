from typing import final, Union

def reversed_text(text: Union[str, bytes]) -> Union[str, bytes]:
    """
    Reverses the given string or bytes object
    """
    if isinstance(text, str):
        return text[::-1]
    elif isinstance(text, bytes):
        return text[::-1]

def is_palindrome(text: str) -> bool:
    """
    Checks if given string is a palindrome
    """
    reversed_text_str = reversed_text(text)
    return text == reversed_text_str

# Test cases
if __name__ == "__main__":
    import doctest
    doctest.testmod()
