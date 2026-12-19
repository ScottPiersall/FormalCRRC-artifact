def find_even_pair(A):
    """
    Counts the number of pairs of integers in a list that xor to an even number.

    Args:
        A (list): A list of integers.

    Returns:
        int: The number of pairs of integers in the list that xor to an even number.
    """
    count = 0
    for i in range(len(A)):
        for j in range(i + 1, len(A)):
            if (A[i] ^ A[j]) % 2 == 0:
                count += 1
    return count

# Test the function
assert find_even_pair([5, 4, 7, 2, 1]) == 4
