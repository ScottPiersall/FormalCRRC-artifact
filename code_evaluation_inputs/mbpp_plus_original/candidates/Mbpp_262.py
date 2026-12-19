from typing import List

def split_two_parts(list1: List[int], L: int) -> tuple[List[int], List[int]]:
    if len(list1) < L:
        raise ValueError("The list is too short to split into two parts of the specified length.")

    return list1[:L], list1[L:]
