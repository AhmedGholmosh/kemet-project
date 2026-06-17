import re
from django.core.exceptions import ValidationError


def validate_password_strength(password: str) -> None:
    """
    Password rules:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    """
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long.")

    if not re.search(r'[A-Z]', password):
        raise ValidationError("Password must contain at least one uppercase letter.")

    if not re.search(r'[a-z]', password):
        raise ValidationError("Password must contain at least one lowercase letter.")

    if not re.search(r'\d', password):
        raise ValidationError("Password must contain at least one digit.")


def validate_username(username: str) -> None:
    """
    Username rules:
    - Minimum 6 characters
    - At least one uppercase letter
    - No spaces allowed
    """
    if len(username) < 6:
        raise ValidationError("Username must be at least 6 characters long.")

    if ' ' in username:
        raise ValidationError("Username must not contain spaces.")

    if not re.search(r'[A-Z]', username):
        raise ValidationError("Username must contain at least one uppercase letter.")


def validate_otp_format(otp: str) -> None:
    """OTP must be exactly 5 digits."""
    if not re.fullmatch(r'\d{5}', str(otp)):
        raise ValidationError("OTP must be exactly 5 digits.")


def validate_interests_count(category_ids: list) -> None:
    """User must choose at least 3 interests, no maximum limit."""
    if len(category_ids) < 3:
        raise ValidationError("You must select at least 3 interests.")
    if len(set(category_ids)) != len(category_ids):
        raise ValidationError("Duplicate interests are not allowed.")
