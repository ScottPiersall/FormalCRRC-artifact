def merge_dictionaries_three(dict1, dict2, dict3):
    """
    Merge three dictionaries into a single dictionary.

    If a key exists in multiple dictionaries, the value from the last dictionary is used.

    Args:
        dict1 (dict): The first dictionary to merge.
        dict2 (dict): The second dictionary to merge.
        dict3 (dict): The third dictionary to merge.

    Returns:
        dict: A new dictionary containing all key-value pairs from the input dictionaries.

    Example:
        >>> merge_dictionaries_three({ "R": "Red", "B": "Black", "P": "Pink" }, { "G": "Green", "W": "White" },{ "O": "Orange", "W": "White", "B": "Black" })
        {'B': 'Black', 'R': 'Red', 'P': 'Pink', 'G': 'Green', 'W': 'White', 'O': 'Orange'}
    """
    # Use the built-in dict.update() method to merge the dictionaries
    merged_dict = dict1.copy()  # Create a copy of the first dictionary
    merged_dict.update(dict2)  # Update the copy with the second dictionary
    merged_dict.update(dict3)  # Update the copy with the third dictionary
    return merged_dict

# Test the function
assert merge_dictionaries_three({ "R": "Red", "B": "Black", "P": "Pink" }, { "G": "Green", "W": "White" },{ "O": "Orange", "W": "White", "B": "Black" })=={'B': 'Black', 'R': 'Red', 'P': 'Pink', 'G': 'Green', 'W': 'White', 'O': 'Orange'}
