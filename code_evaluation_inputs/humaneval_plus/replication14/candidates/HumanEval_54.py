from collections import Counter

def same_chars(s0: str, s1: str):
    """
    Check if two words have the same characters.
    """
    s0_set = set(s0)
    s1_set = set(s1)

    if len(s0_set) != len(s1_set):
        return False

    s0_counter = Counter(s0)
    s1_counter = Counter(s1)

    for char in s0_set:
        if s0_counter[char] != s1_counter[char]:
            return False

    return True
