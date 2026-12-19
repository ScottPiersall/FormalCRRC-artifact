from stack import Stack

def check_expression(exp):
    stack = Stack()
    opening_brackets = "({["
    closing_brackets = ")}]"

    for char in exp:
        if char in opening_brackets:
            stack.push(char)
        elif char in closing_brackets:
            if not stack or stack.pop() != opening_brackets[closing_brackets.index(char)]:
                return False

    return not stack
