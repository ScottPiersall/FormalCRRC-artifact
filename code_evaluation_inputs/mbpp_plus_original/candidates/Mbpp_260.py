import math

def is_prime(n):
    if n <= 1:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    sqrt_n = math.isqrt(n)
    for i in range(3, sqrt_n + 1, 2):
        if n % i == 0:
            return False
    return True

def sieve_of_eratosthenes(limit):
    primes = [True] * (limit + 1)
    primes[0] = primes[1] = False
    for i in range(2, int(math.sqrt(limit)) + 1):
        if primes[i]:
            for j in range(i * i, limit + 1, i * 2):
                primes[j] = False
    return [i for i in range(2, limit + 1) if primes[i]]

def newman_prime(n):
    primes = sieve_of_eratosthenes(10 ** 6)  # Precompute primes up to 10^6
    k, a, b, c = 0, 0, 1, 0
    while True:
        k += 1
        a, b, c = (a + b) % c, c, (a + c) % c
        if is_prime(primes[a]) and is_prime(primes[b]) and is_prime(primes[c]):
            if k == n:
                return primes[a] + primes[b] + primes[c]

assert newman_prime(3) == 7
