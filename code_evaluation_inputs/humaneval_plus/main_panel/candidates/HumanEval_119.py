from collections import deque

def match_parens(lst):
    if len(lst) != 2:
        return "Invalid input. Exactly two strings are expected."

    open_parens = deque()

    for s in lst:
        for c in s:
            if c == '(':
                open_parens.append(c)
            elif c == ')':
                if not open_parens:
                    return 'No'
                open_parens.pop()

    return 'Yes' if not open_parens else 'No'
