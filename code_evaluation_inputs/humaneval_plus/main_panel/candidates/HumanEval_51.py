import re

def remove_vowels(text):
    """
    remove_vowels is a function that takes string and returns string without vowels.
    """
    vowels = 'aeiouAEIOU'
    translated_text = re.sub('[' + vowels + ']', '', text)
    return translated_text
