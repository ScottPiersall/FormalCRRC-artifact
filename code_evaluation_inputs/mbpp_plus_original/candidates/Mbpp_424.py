from typing import Tuple

def extract_rear(test_tuple: Tuple[str, ...]) -> Tuple[str, str, str]:
    return tuple(char for string in test_tuple for char in reversed(list(string))[:1])

# Test the function
assert extract_rear(('Mers', 'for', 'Vers')) == ('s', 'r', 's')
