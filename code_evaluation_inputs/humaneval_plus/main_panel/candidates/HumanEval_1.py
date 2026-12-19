from typing import List
import re

def separate_paren_groups(paren_string: str) -> List[str]:
    """ Input to this function is a string containing multiple groups of nested parentheses. Your goal is to
    separate those group into separate strings and return the list of those.
    Separate groups are balanced (each open brace is properly closed) and not nested within each other
    Ignore any spaces in the input string.
    """

    def is_balanced(paren_group: str) -> bool:
        stack = []
        for p in paren_group:
            if p == '(':
                stack.append(p)
            elif p == ')':
                if not stack or stack.pop() != '(':
                    return False
        return not stack

    # Remove spaces from the input string
    paren_string = re.sub(r'\s', '', paren_string)

    # Initialize an empty list to store the balanced and non-nested groups
    groups = []

    # Iterate through the parentheses in the input string
    i = 0
    while i < len(paren_string):
        # Find the start and end indices of the current group
        j = i + 1
        while j < len(paren_string) and paren_string[j] != ')':
            j += 1

        # If we found a balanced and non-nested group, add it to the list
        if j > i and is_balanced(paren_string[i:j]):
            groups.append(paren_string[i:j])
            i = j + 1
        # If we didn't find a balanced and non-nested group, move to the next character
        else:
            i += 1

    return groups
