def remove_odd(str1):
    """
    This function removes odd characters from a given string.
    It considers the ASCII value of characters to determine if they are odd or even.
    The function returns a new string with only the even characters.

    Parameters:
    str1 (str): The input string.

    Returns:
    str: A new string with only the even characters.
    """
    # Initialize an empty string to store the result
    result = ""

    # Iterate over each character in the input string
    for char in str1:
        # Get the ASCII value of the character
        ascii_val = ord(char)

        # Check if the ASCII value is even
        if ascii_val % 2 == 0:
            # If the ASCII value is even, add the character to the result string
            result += char

    # Return the result string
    return result

# Test the function
assert remove_odd("python") == "yhn"
