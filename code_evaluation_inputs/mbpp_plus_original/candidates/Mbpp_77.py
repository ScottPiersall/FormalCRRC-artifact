from functools import reduce

def is_Diff(n):
    digits = list(map(int, list(str(n))))
    diff = sum(digits) - reduce(lambda x, y: x + y if (x - y) % 9 else x + 9, digits)
    return diff == 0

assert is_Diff(12345) == False
