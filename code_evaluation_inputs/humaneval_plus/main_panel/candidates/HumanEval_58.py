from typing import List
from sortedcontainers import SortedList

def common(l1: List[int], l2: List[int]):
    """Return sorted unique common elements for two lists.

    """
    common_elements = SortedList(l1) & SortedList(l2)
    return list(common_elements)
