from typing import List

def sorted_list_sum(lst: List[str]) -> List[str]:
    # Filter out strings with odd lengths
    odd_length_strings = [word for word in lst if len(word) % 2 != 1]

    # Sort the remaining strings by length and then alphabetically
    sorted_strings = sorted(lst, key=len)

    # Return the sorted list without the odd-length strings
    return [word for word in sorted_strings if len(word) not in {len(str_) for str_ in odd_length_strings}]
