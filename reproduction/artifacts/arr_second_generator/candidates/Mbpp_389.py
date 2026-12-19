def find_lucas(n):
    """
    This function returns the n'th Lucas number.
    
    Lucas numbers are a series of numbers in which each number is the sum of the two preceding ones, 
    starting from 2 and 1. The sequence begins like this: 2, 1, 3, 4, 7, 11, 18, 29, 47, 76, ...

    Args:
        n (int): The position of the Lucas number to be found.

    Returns:
        int: The n'th Lucas number.
    """
    if n <= 0:
        return "Input should be a positive integer."
    elif n == 1:
        return 2
    elif n == 2:
        return 1
    else:
        a, b = 2, 1
        for _ in range(2, n):
            a, b = b, a + b
        return b

# Test the function
assert find_lucas(9) == 76
print("All tests passed.")
