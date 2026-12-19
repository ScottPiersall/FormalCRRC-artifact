def magic_square_test(my_matrix):
    """
    This function checks if a given matrix is a magic square.
    
    A magic square is a square grid filled with distinct positive integers in the range 1 to n^2 such that each cell contains a different integer and the sum of the integers in each row, column, and diagonal is equal.
    
    Parameters:
    my_matrix (list): A 2D list representing the matrix.
    
    Returns:
    bool: True if the matrix is a magic square, False otherwise.
    """
    
    # Check if the matrix is a square
    if not my_matrix or not all(len(row) == len(my_matrix) for row in my_matrix):
        return False
    
    # Get the size of the matrix
    n = len(my_matrix)
    
    # Calculate the expected sum
    expected_sum = n * (n**2 + 1) // 2
    
    # Check rows
    for row in my_matrix:
        if sum(row) != expected_sum:
            return False
    
    # Check columns
    for col in range(n):
        if sum(my_matrix[row][col] for row in range(n)) != expected_sum:
            return False
    
    # Check main diagonal
    if sum(my_matrix[i][i] for i in range(n)) != expected_sum:
        return False
    
    # Check anti-diagonal
    if sum(my_matrix[i][n-i-1] for i in range(n)) != expected_sum:
        return False
    
    # If all checks pass, the matrix is a magic square
    return True

# Test the function
assert magic_square_test([[7, 12, 1, 14], [2, 13, 8, 11], [16, 3, 10, 5], [9, 6, 15, 4]])
