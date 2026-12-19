def remove_Occ(s, ch):
    """
    This function removes the first and last occurrence of a given character from the string.

    Args:
        s (str): The input string.
        ch (str): The character to be removed.

    Returns:
        str: The string with the first and last occurrence of the character removed.
    """
    # Check if the character is in the string
    if ch in s:
        # Find the index of the first occurrence of the character
        first_occ = s.find(ch)
        
        # Find the index of the last occurrence of the character
        last_occ = s.rfind(ch)
        
        # Remove the first occurrence
        s = s[:first_occ] + s[first_occ + 1:]
        
        # Remove the last occurrence
        s = s[:last_occ] + s[last_occ + 1:]
    
    return s

# Test the function
assert remove_Occ("hello", "l") == "heo"
