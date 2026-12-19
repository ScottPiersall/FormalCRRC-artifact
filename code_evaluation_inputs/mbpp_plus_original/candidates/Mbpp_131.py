import string

def reverse_vowels(str1):
    vowels = string.ascii_lowercase + string.ascii_uppercase + 'y'
    vowels_dict = {vowel: i for i, vowel in enumerate(vowels)}
    reversed_vowels = []
    str_list = list(str1)

    for char in str_list:
        if char in vowels:
            reversed_vowels.append(vowels[len(vowels) - vowels_dict[char]])
            str_list[str_list.index(char)] = reversed_vowels.pop()

    return ''.join(str_list)

# Test the function
assert reverse_vowels("Python") == "Python"
