import string

def encode(message):
    vowels = string.ascii_lowercase[0:5]
    vowel_offset = 3
    encoded_message = ""

    for char in message:
        if char.isalpha():
            if char.islower():
                encoded_message += char.upper()
            else:
                encoded_message += char.lower()
        elif char in vowels:
            vowel_index = vowels.index(char)
            new_index = (vowel_index + vowel_offset) % len(vowels)
            encoded_message += vowels[new_index]
        else:
            encoded_message += char

    return encoded_message
