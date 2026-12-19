from typing import List

def flatten_list(list1: List) -> List:
    flat_list = []
    for item in list1:
        if isinstance(item, list):
            flat_list.extend(flatten_list(item))
        else:
            flat_list.append(item)
    return flat_list
