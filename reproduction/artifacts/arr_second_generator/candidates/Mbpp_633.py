def pair_xor_Sum(arr, n):
    """
    This function calculates the sum of XOR of all pairs of numbers in the given list.

    Args:
        arr (list): A list of integers.
        n (int): The number of pairs to consider.

    Returns:
        int: The sum of XOR of all pairs of numbers.

    """
    # Initialize the sum of XOR of pairs to 0
    xor_sum = 0
    
    # Iterate over the list to consider all pairs
    for i in range(len(arr)):
        for j in range(i+1, len(arr)):
            # Calculate the XOR of the current pair
            pair_xor = arr[i] ^ arr[j]
            
            # Add the XOR of the current pair to the total sum
            xor_sum += pair_xor
            
            # If the number of pairs considered is equal to n, break the loop
            if (i+1) + (len(arr) - j) >= n:
                break
                
        # If the number of pairs considered is equal to n, break the loop
        if (i+1) >= n:
            break
            
    return xor_sum

# Test the function
assert pair_xor_Sum([5,9,7,6],4) == 47
