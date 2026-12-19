import re

def text_match_wordz_middle(text):
    words = re.findall(r'\b\w*\b', text)  # Find all words in the text
    for word in words:
        if 'z' in word and (word[0] != 'z' or word[-1] != 'z'):  # Check if 'z' is present in the middle of the word
            return True
    return False
