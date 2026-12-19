from typing import List

def interleave_lists(list1: List[int], list2: List[int], list3: List[int]) -> List[int]:
    assert len(list1) == len(list2) == len(list3), "All lists must have the same length."
    result = []
    for i in range(len(list1)):
        result.append(list1[i])
        result.append(list2[i])
        result.append(list3[i])
    return result
