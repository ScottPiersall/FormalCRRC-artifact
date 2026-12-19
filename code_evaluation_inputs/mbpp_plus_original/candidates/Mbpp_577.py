from math import factorial

def last_Digit_Factorial(n):
    if n <= 1:
        return n

    last_digit = 1
    for i in range(2, n + 1):
        last_digit = (last_digit * i) % 10

    return last_digit

assert last_Digit_Factorial(4) == 4
