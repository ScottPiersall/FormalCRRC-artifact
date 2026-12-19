def is_polite(n):
    """
    This function returns the nth polite number.
    
    A polite number is a number that can be expressed as the sum of two or more consecutive integers.
    
    Parameters:
    n (int): The position of the polite number to be found.
    
    Returns:
    int: The nth polite number.
    """
    
    # Initialize the count of polite numbers
    count = 0
    
    # Initialize the current number
    num = 1
    
    # Loop until we find the nth polite number
    while True:
        # Check if the current number is polite
        if is_polite_helper(num):
            # Increment the count
            count += 1
            
            # If this is the nth polite number, return it
            if count == n:
                return num
        
        # Move to the next number
        num += 1


def is_polite_helper(num):
    """
    This function checks if a number is polite.
    
    A polite number is a number that can be expressed as the sum of two or more consecutive integers.
    
    Parameters:
    num (int): The number to be checked.
    
    Returns:
    bool: True if the number is polite, False otherwise.
    """
    
    # Initialize the sum of consecutive integers
    total = 0
    
    # Initialize the count of consecutive integers
    count = 0
    
    # Initialize the current number
    current_num = 1
    
    # Loop until the sum exceeds the number
    while total <= num:
        # Add the current number to the sum
        total += current_num
        
        # Increment the count
        count += 1
        
        # If the sum equals the number, return True
        if total == num:
            return True
        
        # Move to the next number
        current_num += 1
    
    # If the sum exceeds the number, return False
    return False


# Test the function
assert is_polite(7) == 11
