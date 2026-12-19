import string

def encode_shift(s: str):
    """
    returns encoded string by shifting every character by 5 in the alphabet.
    """
    return "".join([chr(((ord(ch) + 5 - ord("a")) % 26) + ord("a")) for ch in s])

def decode_shift(s: str):
    """
    takes as input string encoded with encode_shift function. Returns decoded string.
    """
    alphabet = string.ascii_lowercase
    encoded_alphabet = encode_shift(alphabet)
    decoded_alphabet = "".join(sorted(list(encoded_alphabet)))
    decoded_s = ""
    for ch in s:
        if ch in decoded_alphabet:
            decoded_s += decoded_alphabet.index(ch) + ord("a") - ord(decoded_alphabet[0])
        else:
            decoded_s += ch
    return decoded_s
