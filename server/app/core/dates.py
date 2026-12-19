from datetime import date


# today is a parameter (not date.today() inside) so tests can pass a fixed day.
def calculate_age(birth_date: date, today: date) -> int:
    had_birthday_this_year = (today.month, today.day) >= (birth_date.month, birth_date.day)
    return today.year - birth_date.year - (0 if had_birthday_this_year else 1)
