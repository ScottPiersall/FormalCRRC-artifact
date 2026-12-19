def count_char_position(str1):
    """
    This function counts the number of characters in a string that occur at the same position in the string as in the English alphabet (case insensitive).

    Parameters:
    str1 (str): The input string.

    Returns:
    int: The number of characters that occur at the same position in the string as in the English alphabet.
    """
    # Convert the string to lowercase for case insensitive comparison
    str1 = str1.lower()
    
    # Initialize a counter for characters that occur at the same position
    count = 0
    
    # Iterate over the characters in the string and their positions
    for i, char in enumerate(str1):
        # Check if the character is an alphabet and its position in the string is the same as its position in the alphabet
        if char.isalpha() and ord(char) - ord('a') == i:
            # Increment the counter if the condition is met
            count += 1
    
    # Return the count
    return count

# Test the function
assert count_char_position("xbcefg") == 2
