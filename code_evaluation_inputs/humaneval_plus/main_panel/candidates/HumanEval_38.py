from typing import List

def encode_cyclic(s: str) -> str:
    """
    returns encoded string by cycling groups of three characters.
    """
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def decode_cyclic(s: str) -> str:
    """
    takes as input string encoded with encode_cyclic function. Returns decoded string.
    """
    if len(s) % 3 != 0:
        raise ValueError("Input string is not properly encoded")

    decoded = []
    for i in range(0, len(s), 3):
        decoded.append(s[i:i+3])

    return "".join(decoded)
