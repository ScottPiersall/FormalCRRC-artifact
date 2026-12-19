def is_majority(arr, n, x):
    """
    This function checks if the given element is the majority element in the sorted array.
    
    Args:
        arr (list): A sorted array.
        n (int): The length of the array.
        x (int): The element to check.
    
    Returns:
        bool: True if the element is the majority element, False otherwise.
    """
    
    # Initialize the count of the element to 0
    count = 0
    
    # Iterate over the array
    for i in range(n):
        # If the current element is equal to the given element, increment the count
        if arr[i] == x:
            count += 1
    
    # If the count of the element is more than n/2, return True
    # Otherwise, return False
    return count > n / 2

# Test the function
assert is_majority([1, 2, 3, 3, 3, 3, 10], 7, 3)
