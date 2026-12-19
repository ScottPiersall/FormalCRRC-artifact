import math

def divisors(n):
    divisors = []
    for i in range(1, int(math.sqrt(n)) + 1):
        if n % i == 0:
            divisors.append(i)
            divisors.append(n // i)
    divisors.append(n)
    return divisors

def amicable_numbers():
    amicable_pairs = set()
    amics = set(range(1, limit + 1))

    for n in amics:
        d_n = sum(divisors(n))
        if d_n < n:
            other = amics.pop(d_n - n)
            if other != n:
                amicable_pairs.add((n, other))

    return amicable_pairs

def amicable_numbers_sum(limit):
    amics = amicable_numbers()
    return sum(amic[0] for amic in amics)

# Test the function
assert amicable_numbers_sum(999) == 504
