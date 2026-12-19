from datetime import timedelta

def dog_age(h_age):
    human_years = h_age
    dog_years = human_years * 7
    return dog_years

assert dog_age(12) == 61
