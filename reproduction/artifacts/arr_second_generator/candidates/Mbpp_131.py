def reverse_vowels(str1):
    """
    Reverses only the vowels in a given string, considering 'y' as a consonant.
    
    Args:
        str1 (str): The input string.
    
    Returns:
        str: The string with vowels reversed.
    """
    
    # Define the set of vowels
    vowels = set('aeiou')
    
    # Convert the string to a list for in-place modification
    str_list = list(str1)
    
    # Initialize two pointers, one at the start and one at the end of the string
    left, right = 0, len(str_list) - 1
    
    # Loop until the pointers meet
    while left < right:
        # If the left character is not a vowel, move the left pointer to the right
        if str_list[left].lower() not in vowels:
            left += 1
        # If the right character is not a vowel, move the right pointer to the left
        elif str_list[right].lower() not in vowels:
            right -= 1
        # If both characters are vowels, swap them and move both pointers
        else:
            str_list[left], str_list[right] = str_list[right], str_list[left]
            left += 1
            right -= 1
    
    # Convert the list back to a string and return it
    return ''.join(str_list)

# Test the function
assert reverse_vowels("Python") == "Python"
