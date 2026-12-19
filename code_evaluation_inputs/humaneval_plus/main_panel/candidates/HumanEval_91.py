from string import punctuation

def is_bored(S):
    """
    Count the number of boredoms in a given string of words.
    A boredom is a sentence that starts with the word "I".
    Sentences are delimited by '.', '?' or '!'.
    """
    boredoms = 0
    words = S.split()
    for i in range(len(words)):
        if i > 0 and words[i-1] in punctuation and words[i] == "I":
            boredoms += 1
    return boredoms
