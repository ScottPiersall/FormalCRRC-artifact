from typing import List

def extract_string(str1: List[str], l: int) -> List[str]:
    if len(str1) < l:
        return str1
    return str1[-l:]

# Test the function
assert extract_string(['Python', 'list', 'exercises', 'practice', 'solution'], 8) == ['practice', 'solution']
