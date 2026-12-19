from collections import Iterable

def dict_depth(d):
    if not isinstance(d, dict) or not d:
        return 0

    max_depth = 0
    for value in d.values():
        depth = dict_depth(value)
        if depth > max_depth:
            max_depth = depth

    if isinstance(d.values(), Iterable) and not isinstance(next(iter(d.values()), None), dict):
        max_depth += 1

    return max_depth + 1

# Test the function
assert dict_depth({'a':1, 'b': {'c': {'d': {}}}}) == 4
