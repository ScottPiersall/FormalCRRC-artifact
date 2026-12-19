from typing import List
import math

def factorize(n: int) -> List[int]:
    """ Return list of prime factors of given integer in the order from smallest to largest.
    Each of the factors should be listed number of times corresponding to how many times it appeares in factorization.
    Input number should be equal to the product of all factors
    """

    def is_prime(num):
        if num <= 1:
            return False
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                return False
        return True

    factors = []
    for i in range(2, n + 1):
        if n % i == 0:
            if is_prime(i):
                count = 1
                while n % i == 0:
                    n //= i
                    count += 1
                factors.append(i)
                factors.append(count)

    if n > 1:
        if is_prime(n):
            factors.append(n)

    return factors
