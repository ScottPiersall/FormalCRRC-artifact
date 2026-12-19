from assertpy import assert_that

def word_len(s):
    if len(s) % 2 != 0:
        return True
    else:
        return False

assert_that(word_len("Hadoop")).is_false()
