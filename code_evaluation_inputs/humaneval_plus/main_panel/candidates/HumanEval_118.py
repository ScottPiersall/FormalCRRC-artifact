import string

def get_closest_vowel(word):
    vowels = set(string.ascii_lowercase)[4:9] + set(string.ascii_uppercase)[4:9]
    if not word or all(c.isalpha() for c in word) and any(c.isconsonant() for c in word[:-1]) and any(c.isconsonant() for c in word[1:]):
        for i in range(1, len(word) - 1):
            if word[i] in vowels and all(word[i - 1].isconsonant() and word[i + 1].isconsonant()):
                return word[i]
    return ""
