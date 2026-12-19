from operator import itemgetter

def subject_marks(subjectmarks):
    sorted_subjectmarks = sorted(subjectmarks, key=itemgetter(1))
    return sorted_subjectmarks

# Test the function
assert subject_marks([('English', 88), ('Science', 90), ('Maths', 97), ('Social sciences', 82)]) == [('Social sciences', 82), ('English', 88), ('Science', 90), ('Maths', 97)]
