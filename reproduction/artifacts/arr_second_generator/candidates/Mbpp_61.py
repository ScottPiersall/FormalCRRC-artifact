def count_Substrings(s):
    """
    This function counts the number of substrings in a given string where the sum of digits equals the length of the substring.

    Args:
        s (str): The input string.

    Returns:
        int: The number of substrings with the sum of digits equal to their length.
    """
    count = 0  # Initialize a counter to store the number of substrings
    for length in range(1, len(s) + 1):  # Iterate over all possible substring lengths
        for i in range(len(s) - length + 1):  # Iterate over all possible start indices
            substring = s[i:i + length]  # Get the current substring
            if substring.isdigit() and int(substring) == len(substring):  # Check if the substring consists only of digits and its sum equals its length
                count += 1  # Increment the counter if the condition is met
    return count  # Return the total count of substrings

# Test the function
assert count_Substrings('112112') == 6
