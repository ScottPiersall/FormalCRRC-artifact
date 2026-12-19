from math import sqrt

def divisor(n):
    if n < 2:
        return 1
    count = 0
    for i in range(1, int(sqrt(n)) + 1):
        if n % i == 0:
            count += 1
            if i != n // i:
                count += 1
    return count + 1

assert divisor(15) == 4
