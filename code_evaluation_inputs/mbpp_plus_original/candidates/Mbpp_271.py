from functools import reduce

def even_Power_Sum(n):
    # Generate a list of even numbers up to n
    evens = list(filter(lambda x: x % 2 == 0, range(1, n + 1)))

    # Raise each even number to the fifth power and sum the results
    result = reduce(lambda a, b: a + b**5, evens)

    return result

# Test the function
assert even_Power_Sum(2) == 1056
