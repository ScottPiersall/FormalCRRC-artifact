import math

def next_Perfect_Square(N):
    square = math.ceil(math.sqrt(N)) ** 2
    if square != N:
        return square
    else:
        return next_Perfect_Square(square + 1)

# Test the function
assert next_Perfect_Square(35) == 36
