def reverse_words(s):
    """
    This function takes a string of words separated by spaces and returns a tuple of words in reverse order.

    Args:
        s (str): The input string.

    Returns:
        tuple: A tuple of words in reverse order.
    """
    # Split the input string into a list of words
    words = s.split()
    
    # Reverse the list of words
    reversed_words = words[::-1]
    
    # Convert the list of words back into a tuple
    reversed_words = tuple(reversed_words)
    
    return reversed_words

# Test the function
assert reverse_words("python program") == ("program", "python")
