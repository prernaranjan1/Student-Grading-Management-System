import re


def not_empty(value, field_name="Field"):
    if value is None or str(value).strip() == "":
        return False, f"{field_name} cannot be empty."
    return True, ""


def is_selected(value, field_name="Field"):
    if value is None or str(value).strip() == "" or str(value).lower() == "select":
        return False, f"Please select a {field_name}."
    return True, ""


def is_valid_roll(roll):
    if roll is None or str(roll).strip() == "":
        return False, "Please enter Roll Number."
    roll = str(roll).strip()
    # basic pattern: alphanumeric, hyphens and underscores allowed
    if not re.match(r"^[A-Za-z0-9_-]+$", roll):
        return False, "Roll Number contains invalid characters. Use letters and numbers only."
    return True, ""


def is_valid_email(email):
    if email is None or str(email).strip() == "":
        return False, "Please enter Email."
    email = email.strip()
    # simple email regex
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Please enter a valid Email address."
    return True, ""


def is_valid_contact(contact):
    if contact is None or str(contact).strip() == "":
        return False, "Please enter Contact Number."
    contact = re.sub(r"\D", "", str(contact))
    if len(contact) < 7 or len(contact) > 15:
        return False, "Please enter a valid Contact Number."
    return True, ""


def is_valid_marks(marks_str):
    if marks_str is None or str(marks_str).strip() == "":
        return False, "Marks cannot be empty.", None
    try:
        marks = float(str(marks_str).strip())
    except ValueError:
        return False, "Marks must be a number.", None
    if marks < 0 or marks > 100:
        return False, "Marks must be between 0 and 100.", None
    return True, "", marks
