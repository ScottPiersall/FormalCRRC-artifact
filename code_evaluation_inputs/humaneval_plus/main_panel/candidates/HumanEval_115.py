import math

def max_fill(grid, capacity):
    # Calculate the number of columns in the grid
    n_cols = len(grid[0])

    # Initialize the total number of lowerings
    total_lowerings = 0

    # Iterate through each row in the grid
    for row in grid:
        # Calculate the number of fillings in the current row
        fillings = math.floor(n_cols / capacity)

        # If the number of remaining wells is less than the capacity,
        # adjust the number of fillings accordingly
        remaining = n_cols % capacity
        if remaining > 0:
            fillings += 1
            remaining = 0

        # Update the total number of lowerings
        total_lowerings += fillings

        # Empty the wells in the current row
        for _ in range(fillings):
            row[:capacity] = [0] * capacity

    return total_lowerings
