from collections import Counter

def find_max(words):
    max_chars = 0
    max_word = ""
    word_counters = {}

    for word in words:
        counter = Counter(word)
        unique_chars = len(counter)
        if unique_chars > max_chars:
            max_chars = unique_chars
            max_word = word
        elif unique_chars == max_chars and word < max_word:
            max_word = word

    return max_word
