from typing import Tuple, Iterable, Any

def remove_nested(test_tup: Tuple) -> Tuple:
    def flatten(nested_list: Iterable) -> Iterable:
        for item in nested_list:
            if isinstance(item, Iterable) and not isinstance(item, (str, bytes)):
                yield from flatten(item)
            else:
                yield item

    flat_list = list(flatten(test_tup))
    return tuple(filter(lambda x: not isinstance(x, tuple), flat_list))
