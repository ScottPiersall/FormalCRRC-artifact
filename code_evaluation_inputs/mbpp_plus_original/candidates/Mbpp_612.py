from typing import List

def merge(lst: List[List[str]]) -> List[List[str]]:
    result = [[] for _ in range(2)]

    for sublist in lst:
        result[0].append(sublist[0])
        result[1].append(sublist[1])

    return result

# Test the function
assert merge([['x', 'y'], ['a', 'b'], ['m', 'n']]) == [['x', 'a', 'm'], ['y', 'b', 'n']]
