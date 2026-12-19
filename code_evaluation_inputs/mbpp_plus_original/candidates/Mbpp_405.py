def check_tuplex(tuplex, element):
    if element in tuplix:
        return True
    else:
        return False

# Test the function
assert check_tuplex(("w", 3, "r", "e", "s", "o", "u", "r", "c", "e"),'r')==True
