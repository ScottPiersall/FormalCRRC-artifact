from math import sqrt

def sumofFactors(n):
    factors = []
    for i in range(1, int(sqrt(n)) + 1):
        if n % i == 0:
            factors.append(i)
            factors.append(n // i)

    factors = list(set(factors))  # Remove duplicates
    factors = [x for x in factors if x % 2 == 0]  # Keep only even factors
    return sum(factors)

assert sumofFactors(18) == 26
