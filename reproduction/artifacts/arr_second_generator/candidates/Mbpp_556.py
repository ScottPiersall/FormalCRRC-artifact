def find_Odd_Pair(A, N):
    """
    This function counts the number of pairs in the list A whose xor value is odd.

    Args:
        A (list): A list of integers.
        N (int): The size of the list.

    Returns:
        int: The number of pairs whose xor value is odd.
    """
    count = 0
    for i in range(N):
        for j in range(i+1, N):
            # If the xor of two numbers is odd, then one number must be odd and the other must be even.
            # So, we count the number of odd numbers in the list and multiply it by the number of even numbers.
            # This is because each odd number can be paired with each even number to get an odd xor value.
            if (A[i] % 2 == 1 and A[j] % 2 == 0) or (A[i] % 2 == 0 and A[j] % 2 == 1):
                count += 1
    return count

# Test the function
assert find_Odd_Pair([5,4,7,2,1],5) == 6
