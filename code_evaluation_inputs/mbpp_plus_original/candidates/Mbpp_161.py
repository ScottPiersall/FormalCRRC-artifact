from typing import List

def remove_elements(list1: List[int], list2: List[int]) -> List[int]:
    result = [element for element in list1 if element not in list2]
    return result
