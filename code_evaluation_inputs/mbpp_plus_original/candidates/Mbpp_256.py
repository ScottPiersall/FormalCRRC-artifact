from math import sqrt

def count_Primes_nums(n):
    primes = [2]
    for num in range(3, int(sqrt(n)) + 1):
        if all(num % i != 0 for i in primes):
            primes.append(num)
    return len(primes) + sum(1 for num in range(2, n) if num not in primes)

assert count_Primes_nums(5) == 2
