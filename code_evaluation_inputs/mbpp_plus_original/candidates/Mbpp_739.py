from math import ceil, sqrt

def is_n_digits(num, n):
    return len(str(num)) == n

def triangular_numbers(limit=None):
    count = 0
    num = 0
    while True:
        num += count + 1
        count += 1
        if limit is not None and num > limit:
            break
        yield num

def find_Index(n):
    triangular_numbers_list = list(triangular_numbers(limit=10 ** (n - 1)))
    for i, num in enumerate(triangular_numbers_list):
        if is_n_digits(num, n):
            return i + 1

assert find_Index(2) == 4
