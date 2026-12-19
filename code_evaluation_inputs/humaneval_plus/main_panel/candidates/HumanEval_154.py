from itertools import cycle, islice

def cycpattern_check(a, b):
    """Check if the second word or any of its rotations is a substring in the first word"""
    # Ensure that the first word is longer than the second word
    if len(a) < len(b):
        a, b = b, a

    # Generate all rotations of the second word
    rotations = cycle(b + b)

    # Check each rotation as a substring in the first word
    for rotation in rotations:
        if rotation in a:
            return True

    # If no rotation is found, return False
    return False
