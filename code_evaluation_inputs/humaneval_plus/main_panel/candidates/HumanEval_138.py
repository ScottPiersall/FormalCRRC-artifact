from itertools import combinations

def is_equal_to_sum_even(n):
    """Evaluate whether the given number n can be written as the sum of exactly 4 positive even numbers
    Example
    is_equal_to_sum_even(4) == False
    is_equal_to_sum_even(6) == False
    is_equal_to_sum_even(8) == True
    """
    if n % 4 != 0:
        return False

    candidates = list(range(2, n // 2 + 1))
    for a, b, c, d in combinations(candidates, 4):
        if a + b + c + d == n:
            return True
    return False
