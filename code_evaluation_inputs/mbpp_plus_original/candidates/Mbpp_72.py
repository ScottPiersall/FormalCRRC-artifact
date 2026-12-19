from math import sqrt

def dif_Square(n):
    for a in range(int(sqrt(n)) + 1):
        for b in range(a, int(-sqrt(n)) - 1, -1):
            if (a ** 2 - b ** 2) == n:
                return True
    return False

# Test the function
assert dif_Square(5) == True
