from functools import reduce

def find_Parity(x):
    return not bool(reduce(lambda a, b: a + b, [abs(i) for i in range(1, x + 1) if x % i == 0]))

assert find_Parity(12) == False
