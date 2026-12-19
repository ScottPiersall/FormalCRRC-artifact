from collections import MutableMapping

def drop_empty(dict1: MutableMapping) -> MutableMapping:
    return {key: value for key, value in dict1.items() if value is not None}

# Test the function
assert drop_empty({'c1': 'Red', 'c2': 'Green', 'c3':None}) == {'c1': 'Red', 'c2': 'Green'}
