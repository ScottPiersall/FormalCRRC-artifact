from collections import deque

def tuple_to_dict(test_tup):
    if len(test_tup) % 2 != 0:
        raise ValueError("Input tuple must have an even number of elements.")

    q = deque(test_tup)
    result = {}

    while len(q) > 0:
        result[q.popleft()] = q.popleft()

    return result
