from itertools import chain, islice

def unique_digits(x):
    """Given a list of positive integers x. return a sorted list of all
    elements that hasn't any even digit.

    Note: Returned list should be sorted in increasing order.
    """

    def has_even_digit(n):
        return any(d % 2 == 0 for d in str(n))

    return sorted(list(filter(lambda n: not has_even_digit(n), x)))

# Test cases
print(unique_digits([15, 33, 1422, 1]))  # [1, 15, 33]
print(unique_digits([152, 323, 1422, 10]))  # []
