from collections import deque

def count_first_elements(test_tup):
    q = deque(test_tup)
    count = 0
    while q and isinstance(q[0], tuple):
        q.popleft()
    while q:
        count += 1
        q.popleft()
    return count

# Test the function
assert count_first_elements((1, 5, 7, (4, 6), 10)) == 3
