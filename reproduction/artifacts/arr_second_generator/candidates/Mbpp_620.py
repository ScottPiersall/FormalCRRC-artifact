from itertools import combinations

def largest_subset(a):
    """
    Find the size of the largest subset of a list of numbers so that every pair is divisible.

    Args:
    a (list): A list of numbers.

    Returns:
    int: The size of the largest subset.
    """
    def is_divisible(subset):
        # Check if every pair in the subset is divisible
        for pair in combinations(subset, 2):
            if pair[0] % pair[1] != 0 and pair[1] % pair[0] != 0:
                return False
        return True

    max_size = 0
    for r in range(1, len(a) + 1):
        for subset in combinations(a, r):
            if is_divisible(subset):
                max_size = max(max_size, len(subset))
    return max_size

# Test the function
assert largest_subset([1, 3, 6, 13, 17, 18]) == 4
