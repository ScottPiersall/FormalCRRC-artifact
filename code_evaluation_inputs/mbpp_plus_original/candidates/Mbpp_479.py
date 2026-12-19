import math

def first_Digit(n):
    if n < 0:
        n *= -1
    return int(abs(n) % 10)

# Test the function
assert first_Digit(123) == 1
assert first_Digit(-123) == 1
assert first_Digit(1024) == 1
assert first_Digit(-1024) == 1
assert first_Digit(999) == 9
assert first_Digit(-999) == 9
