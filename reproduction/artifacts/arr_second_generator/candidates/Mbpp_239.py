def get_total_number_of_sequences(m, n):
    """
    This function calculates the total number of possible sequences of length n, 
    where each element is a positive integer and is greater than or equal to twice 
    the previous element but less than or equal to m.

    Args:
        m (int): The upper limit of the sequence.
        n (int): The length of the sequence.

    Returns:
        int: The total number of possible sequences.
    """
    # Initialize a list to store the number of possible sequences for each length
    dp = [0] * (n + 1)
    
    # There is only one way to form a sequence of length 1, which is to choose any number from 1 to m
    dp[1] = m
    
    # For each length from 2 to n
    for i in range(2, n + 1):
        # Initialize the number of possible sequences for the current length to 0
        dp[i] = 0
        # For each possible previous element
        for j in range(1, m // 2 + 1):
            # If the previous element is less than or equal to m // 2, 
            # then the current element can be any number from 2 * j to m
            if j <= m // 2:
                dp[i] += m - 2 * j + 1
            # If the previous element is greater than m // 2, 
            # then the current element can be any number from 2 * j to m
            else:
                dp[i] += m - j + 1
    
    # Return the total number of possible sequences for length n
    return dp[n]

# Test the function
assert get_total_number_of_sequences(10, 4) == 4
