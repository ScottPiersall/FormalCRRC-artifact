from math import ceil

def is_prime(n):
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True

def intersection(interval1, interval2):
    start1, end1 = interval1
    start2, end2 = interval2

    if end1 < start2 or end2 < start1:
        return "NO"

    start = max(start1, start2)
    end = min(end1, end2)

    if end < start:
        return "NO"

    length = ceil(end - start + 1)
    if length == 1:
        return "YES"
    return "YES" if is_prime(length) else "NO"

# Test cases
print(intersection((1, 2), (2, 3)))  # NO
print(intersection((-1, 1), (0, 4)))  # NO
print(intersection((-3, -1), (-5, 5)))  # YES
print(intersection((1, 3), (2, 4)))  # NO
print(intersection((0, 10), (5, 15)))  # YES
