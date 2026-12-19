def max_run_uppercase(test_str):
    """
    This function finds the maximum run of uppercase characters in a given string.

    Args:
        test_str (str): The input string to find the maximum run of uppercase characters.

    Returns:
        int: The length of the maximum run of uppercase characters.

    """
    # Initialize variables to keep track of the maximum run and the current run
    max_run = 0
    current_run = 0

    # Iterate over each character in the string
    for char in test_str:
        # Check if the character is uppercase
        if char.isupper():
            # If the character is uppercase, increment the current run
            current_run += 1
            # Update the maximum run if the current run is longer
            max_run = max(max_run, current_run)
        else:
            # If the character is not uppercase, reset the current run
            current_run = 0

    # Return the maximum run of uppercase characters
    return max_run

# Test the function
assert max_run_uppercase('GeMKSForGERksISBESt') == 5
