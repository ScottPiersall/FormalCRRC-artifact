from re import finditer, sub

def fix_spaces(text):
    """
    Given a string text, replace all spaces in it with underscores,
    and if a string has more than 2 consecutive spaces,
    then replace all consecutive spaces with -

    fix_spaces("Example") == "Example"
    fix_spaces("Example 1") == "Example_1"
    fix_spaces(" Example 2") == "_Example_2"
    fix_spaces(" Example   3") == "_Example-3"
    """
    # Replace single spaces with underscores
    text = text.replace(" ", "_")

    # Find groups of more than 2 consecutive spaces
    matches = finditer(r'\s{3,}', text)

    # Replace groups of more than 2 consecutive spaces with a single '-'
    for match in matches:
        text = text.replace(match.group(), '-')

    return text
