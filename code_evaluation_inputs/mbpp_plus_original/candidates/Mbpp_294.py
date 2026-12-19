from typing import List
import operator

def max_val(listval: List) -> any:
    if not listval:
        raise ValueError("List cannot be empty")

    max_value = max(listval, key=operator.methodcaller('__eq__', None))

    for item in listval:
        if isinstance(item, (int, float)) and item > max_value:
            max_value = item

    return max_value
