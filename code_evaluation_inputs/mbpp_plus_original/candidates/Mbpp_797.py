from functools import reduce

def sum_in_range(l, r):
    return sum(i for i in range(l, r+1) if i % 2 != 0)

assert sum_in_range(2, 5) == 8
