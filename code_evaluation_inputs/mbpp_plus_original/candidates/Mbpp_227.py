from functools import reduce

def min_of_three(a, b, c):
    return min(reduce((lambda x, y: [x[0], y[0]], [(a, a), (b, b), (c, c)]), key=lambda x: x[1]))

assert min_of_three(10, 20, 0) == 0
