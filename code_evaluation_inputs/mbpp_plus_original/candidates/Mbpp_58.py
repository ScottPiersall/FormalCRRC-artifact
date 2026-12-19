from functools import reduce

def opposite_Signs(x, y):
    return reduce(lambda a, b: a and (b > 0 != a > 0), [x, y], True)

# Test the function
assert opposite_Signs(1, -2) == True
