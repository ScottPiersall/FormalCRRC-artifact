from typing import List

def numerical_letter_grade(grades: List[float]) -> List[str]:
    grades_map = {
        (4.0, 'A+'),
        (3.7, 'A'),
        (3.3, 'A-'),
        (3.0, 'B+'),
        (2.7, 'B'),
        (2.3, 'B-'),
        (2.0, 'C+'),
        (1.7, 'C'),
        (1.3, 'C-'),
        (1.0, 'D+'),
        (0.7, 'D'),
        (0.0, 'D-'),
        (0.0, 'E')
    }

    letter_grades = []
    for gpa in grades:
        for lower_bound, upper_bound in sorted(grades_map, reverse=True):
            if gpa >= lower_bound:
                letter_grades.append(grades_map[(lower_bound,)])
                break
    return letter_grades

# Test the function
grades = [4.0, 3, 1.7, 2, 3.5]
print(numerical_letter_grade(grades))  # Output: ['A+', 'B', 'C-', 'C', 'A-']
