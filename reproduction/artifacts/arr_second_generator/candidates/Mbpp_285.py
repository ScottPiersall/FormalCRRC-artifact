import re

def text_match_two_three(text):
    """
    Checks whether a string contains the 'a' character followed by two or three 'b' characters.

    Args:
        text (str): The input string to check.

    Returns:
        bool: True if the string matches the pattern, False otherwise.
    """
    pattern = r"a(b{2,3})"
    return bool(re.search(pattern, text))

# Test cases
assert not text_match_two_three("ac")
assert text_match_two_three("abbb")
assert text_match_two_three("abbbb")
assert not text_match_two_three("ab")
assert not text_match_two_three("abc")
assert not text_match_two_three("abbbbc")
