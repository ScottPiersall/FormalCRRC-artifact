def cal_sum(n):
    """
    Calculate the sum of the first n Perrin numbers.

    The Perrin sequence is a series of numbers in which each number is the sum of the two preceding numbers, 
    starting with 3 and 0.

    Args:
        n (int): The number of Perrin numbers to sum.

    Returns:
        int: The sum of the first n Perrin numbers.
    """
    if n <= 0:
        return 0

    # Initialize the first three Perrin numbers
    a, b, c = 3, 0, 0

    # Initialize the sum of Perrin numbers
    total = 3

    # Generate the first n Perrin numbers and calculate their sum
    for _ in range(2, n):
        a, b, c = b, c, a + b
        total += c

    return total
