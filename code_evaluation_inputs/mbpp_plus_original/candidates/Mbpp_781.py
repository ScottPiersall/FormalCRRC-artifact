from math import sqrt

def count_divisors(n):
    count = 1
    for i in range(2, int(sqrt(n)) + 1):
        if n % i == 0:
            count += 1
            n //= i
    if n > 1:
        count += 1
    return count

assert count_divisors(10) == 4
