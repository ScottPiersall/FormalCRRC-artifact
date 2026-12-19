def get_max_sum(n):
    """
    This function calculates the maximum sum possible by using the given equation 
    f(n) = max( (f(n/2) + f(n/3) + f(n/4) + f(n/5)), n).
    
    Args:
        n (int): The input number.
    
    Returns:
        int: The maximum sum possible.
    """
    
    # Create a dictionary to store the results of subproblems
    memo = {1: 1}
    
    def helper(x):
        # If the result is already in the memo, return it
        if x in memo:
            return memo[x]
        
        # Calculate the maximum sum for the current number
        max_sum = max(x, 
                      helper(x // 2) + helper(x // 3) + helper(x // 4) + helper(x // 5))
        
        # Store the result in the memo
        memo[x] = max_sum
        
        return max_sum
    
    return helper(n)

# Test the function
assert get_max_sum(60) == 106
