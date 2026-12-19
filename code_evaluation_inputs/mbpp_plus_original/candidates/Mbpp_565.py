from assertpy import assert_that

def split(word):
    return list(word)

assert_that(split('python')).is_equal_to(['p', 'y', 't', 'h', 'o', 'n'])
