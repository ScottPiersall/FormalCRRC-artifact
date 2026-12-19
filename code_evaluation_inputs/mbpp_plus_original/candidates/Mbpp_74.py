from typing import List

def is_samepatterns(colors: List[str], patterns: List[str]) -> bool:
    if len(colors) != len(patterns):
        return False

    for color, pattern in zip(colors, patterns):
        if color != pattern and color != pattern[0]:
            return False

    return True

# Test case
assert is_samepatterns(["red", "green", "green"], ["a", "b", "b"]) == True
