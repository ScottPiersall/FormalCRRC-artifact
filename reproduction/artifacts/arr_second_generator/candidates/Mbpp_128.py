def long_words(n, s):
    """
    This function takes an integer n and a string s as input, 
    and returns a list of words from s that are longer than n characters.

    Args:
        n (int): The minimum length of words to be included in the output.
        s (str): The input string containing words separated by spaces.

    Returns:
        list: A list of words from s that are longer than n characters.
    """
    # Split the input string into a list of words
    words = s.split()
    
    # Use a list comprehension to filter words longer than n characters
    long_word_list = [word for word in words if len(word) > n]
    
    return long_word_list

# Test the function
assert long_words(3, "python is a programming language") == ['python', 'programming', 'language']
