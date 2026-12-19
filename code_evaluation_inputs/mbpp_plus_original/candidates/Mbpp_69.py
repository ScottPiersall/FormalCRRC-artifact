from typing import List

def is_sublist(l: List[int], s: List[int]) -> bool:
    if not s:
        return True

    for i in range(len(l) - len(s) + 1):
        if l[i:i+len(s)] == s:
            return True

    return False
