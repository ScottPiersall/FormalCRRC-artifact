from functools import wraps

def reverse(n):
    return int(str(n)[::-1])

def check(n):
    if not isinstance(n, int):
        raise TypeError("Input must be an integer.")
    if n < 10:
        return False
    reversed_n = reverse(n)
    return n * 2 - 1 == reversed_n

# Test the function
assert check(70) == False
