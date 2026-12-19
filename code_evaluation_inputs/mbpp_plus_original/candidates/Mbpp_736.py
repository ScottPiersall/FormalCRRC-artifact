from bisect import bisect_left

def left_insertion(a, x):
    index = bisect_left(a, x)
    return index if index > 0 else 0

# Test the function
assert left_insertion([1, 2, 4, 5], 6) == 4
