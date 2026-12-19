import math

def words_in_sentence(sentence):
    words = sentence.split()
    prime_words = []
    for word in words:
        if all(i > 1 and (i not in range(2, 10) or any(word % j != 0 for j in range(2, int(math.sqrt(word) + 1))))) and len(word) > 1:
            prime_words.append(word)
    return " ".join(prime_words)
