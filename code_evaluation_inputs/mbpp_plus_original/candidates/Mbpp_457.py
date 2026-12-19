from typing import List
import sys

def Find_Min(lst: List[List[int]]) -> List[int]:
    if not lst:
        raise ValueError("List cannot be empty.")

    return min(lst, key=len)

if __name__ == "__main__":
    assert Find_Min([[1], [1, 2], [1, 2, 3]]) == [1]
