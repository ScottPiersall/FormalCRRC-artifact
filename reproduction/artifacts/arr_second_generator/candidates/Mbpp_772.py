def remove_length(test_str, K):
    """
    This function removes all the words with length K from the given string.

    Args:
        test_str (str): The input string.
        K (int): The length of words to be removed.

    Returns:
        str: The string with all words of length K removed.
    """
    words = test_str.split()  # Split the string into a list of words
    filtered_words = [word for word in words if len(word) != K]  # Filter out words of length K
    return ' '.join(filtered_words)  # Join the filtered words back into a string

# Test the function
assert remove_length('The person is most value tet', 3) == 'The is most value'
