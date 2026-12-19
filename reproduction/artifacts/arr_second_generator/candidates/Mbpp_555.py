def difference(n):
    """
    Calculate the difference between the sum of cubes of the first n natural numbers 
    and the sum of the first n natural numbers.

    Args:
        n (int): The number of natural numbers to consider.

    Returns:
        int: The difference between the sum of cubes and the sum of the first n natural numbers.
    """
    # Calculate the sum of cubes of the first n natural numbers
    sum_of_cubes = sum(i**3 for i in range(1, n+1))
    
    # Calculate the sum of the first n natural numbers
    sum_of_numbers = n * (n + 1) // 2
    
    # Return the difference between the two sums
    return sum_of_cubes - sum_of_numbers

# Test the function
assert difference(3) == 30
