import math

def perfect_squares(a, b):
    squares = set()
    for num in range(int(math.sqrt(b)) + 1):
        squares.add(num**2)

    return list(filter(lambda x: x >= a, squares))
