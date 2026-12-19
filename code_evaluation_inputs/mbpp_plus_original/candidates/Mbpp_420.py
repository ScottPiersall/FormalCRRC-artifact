from functools import reduce

def cube_Sum(n):
    # Generate a list of even numbers up to n
    evens = list(filter(lambda x: x % 2 == 0, range(1, n + 1)))

    # Calculate the cube of each number and sum them up
    return sum(map(lambda x: x ** 3, evens))

assert cube_Sum(2) == 72
