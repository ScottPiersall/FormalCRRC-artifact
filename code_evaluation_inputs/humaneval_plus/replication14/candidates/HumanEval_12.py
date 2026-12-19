from typing import List, Optional

def longest(strings: List[str]) -> Optional[str]:
    """ Out of list of strings, return the longest one. Return the first one in case of multiple
    strings of the same length. Return None in case the input list is empty.
    """
    if not strings:
        return None

    max_length = max(map(len, strings))
    max_length_strings = [s for s in strings if len(s) == max_length]

    return max_length_strings[0] if max_length_strings else strings[0]

# Test cases
print(longest([]))
print(longest(['a', 'b', 'c']))
print(longest(['a', 'bb', 'ccc']))
