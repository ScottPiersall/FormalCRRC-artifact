from math import sqrt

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

def is_polite(n):
    while True:
        number = n
        digits = list(str(number))
        digits.sort(reverse=True)
        number_str = ''.join(digits)
        if is_prime(int(number_str)):
            return number
        n += 1

assert is_polite(7) == 11
