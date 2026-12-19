def convert_list_dictionary(l1, l2, l3):
    """
    This function takes three lists as input and returns a list of dictionaries.
    Each dictionary in the list has a key from the first list and a value which is another dictionary.
    The inner dictionary has a key from the second list and a value from the third list.

    Args:
        l1 (list): The first list containing keys for the outer dictionaries.
        l2 (list): The second list containing keys for the inner dictionaries.
        l3 (list): The third list containing values for the inner dictionaries.

    Returns:
        list: A list of dictionaries where each dictionary has a key from l1 and an inner dictionary with keys from l2 and values from l3.
    """
    return [{key1: {key2: value}} for key1, key2, value in zip(l1, l2, l3)]

# Test the function
assert convert_list_dictionary(["S001", "S002", "S003", "S004"],["Adina Park", "Leyton Marsh", "Duncan Boyle", "Saim Richards"], [85, 98, 89, 92]) == [{'S001': {'Adina Park': 85}}, {'S002': {'Leyton Marsh': 98}}, {'S003': {'Duncan Boyle': 89}}, {'S004': {'Saim Richards': 92}}]
