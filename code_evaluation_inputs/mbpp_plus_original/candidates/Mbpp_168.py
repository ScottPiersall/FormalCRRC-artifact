from collections import Counter

def frequency(a, x):
    return len(list(filter(lambda y: y == x, a)))

# Test the function
assert frequency([1,2,3], 4) == 0
