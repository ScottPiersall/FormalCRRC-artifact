import math

def even_binomial_Coeff_Sum(n):
    a, b = 1, 1
    total = 0
    for i in range(n):
        if i % 2 == 0:
            total += a
        a, b = a * (n - i), b * (i + 1)

    return total

assert even_binomial_Coeff_Sum(4) == 8
