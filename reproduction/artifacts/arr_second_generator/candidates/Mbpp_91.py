def find_substring(lst, sub_str):
    """
    This function checks if a given substring is present in any of the strings in a list.

    Args:
        lst (list): A list of string values.
        sub_str (str): The substring to be searched.

    Returns:
        bool: True if the substring is found, False otherwise.
    """
    for string in lst:
        if sub_str in string:
            return True
    return False

# Test the function
assert find_substring(["red", "black", "white", "green", "orange"], "ack")
print("All test cases pass.")
