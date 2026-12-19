from typing import List

def sort_third(l: List[int]) -> List[int]:
    """This function takes a list l and returns a list l' such that
    l' is identical to l in the indicies that are not divisible by three, while its values at the indicies that are divisible by three are equal
    to the values of the corresponding indicies of l, but sorted.
    """
    result = l[:]
    for i in range(2, len(l), 3):
        if i + 2 < len(l):
            result[i] = sorted(l[i:i+3])[1]
    return result
