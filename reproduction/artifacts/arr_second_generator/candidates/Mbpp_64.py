def subject_marks(subjectmarks):
    """
    Sorts a list of tuples based on the second value of each tuple.

    Args:
        subjectmarks (list): A list of tuples, where each tuple contains a subject and its mark.

    Returns:
        list: The sorted list of tuples.
    """
    return sorted(subjectmarks, key=lambda x: x[1])

# Test the function
assert subject_marks([('English', 88), ('Science', 90), ('Maths', 97), ('Social sciences', 82)]) == \
    [('Social sciences', 82), ('English', 88), ('Science', 90), ('Maths', 97)]
