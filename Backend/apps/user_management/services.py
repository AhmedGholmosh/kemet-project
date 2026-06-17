"""
services.py — Business logic layer.
Views stay thin; all heavy work happens here.
"""

from django.db import transaction

from .models import User, Category, UserInterest
from utils.otp_generator import generate_otp
from utils.email_sender import send_otp_email
from utils.redis_client import (
    store_otp, get_otp, delete_otp,
    store_pending_user, get_pending_user, delete_pending_user,
)


# ─────────────────────────────────────────────
# SIGNUP  (step 1)
# ─────────────────────────────────────────────

def initiate_signup(validated_data: dict) -> None:
    """
    Cache the user's form data and send a verification OTP.
    Nothing is written to the DB yet.

    validated_data keys: username, first_name, last_name, email,
                         password (already hashed), date_of_birth (optional),
                         nationality_id (optional int FK)
    """
    email = validated_data['email']

    print(f"DEBUG [services.py] - Before Redis Storage: {email}")   # 🆕 debug log
    # Store signup payload until OTP is confirmed
    store_pending_user(email, validated_data)

    # Generate & send OTP
    otp = generate_otp()
    store_otp(email, otp)

    print(f"DEBUG [services.py] - During Email Dispatch: {email}")  # 🆕 debug log
    send_otp_email(email, otp)


# ─────────────────────────────────────────────
# OTP VERIFICATION  (step 2)
# ─────────────────────────────────────────────

def verify_otp_and_create_user(email: str, submitted_otp: str) -> User:
    """
    Validate OTP → create User in DB → clean up Redis keys.
    Returns the newly created User instance.
    Raises ValueError on bad/expired OTP or missing pending data.
    """
    stored_otp = get_otp(email)

    if stored_otp is None:
        raise ValueError("OTP has expired. Please sign up again.")

    if stored_otp != submitted_otp:
        raise ValueError("Invalid OTP. Please try again.")

    pending = get_pending_user(email)
    if pending is None:
        raise ValueError("Session data lost. Please sign up again.")

    # Write to DB inside a transaction
    with transaction.atomic():
        dob            = pending.get('date_of_birth') or None
        nationality_id = pending.get('nationality_id')  # int FK or None

        user = User(
            Username=pending['username'],
            First_Name=pending['first_name'],
            Last_Name=pending['last_name'],
            Email=pending['email'],
            Password=pending['password'],
            BirthDate=dob,
            Nationality_id=nationality_id,   # FK assignment via _id suffix
            Role_id=2,
        )
        user.save()

    # Clean Redis
    delete_otp(email)
    delete_pending_user(email)

    return user


# ─────────────────────────────────────────────
# INTERESTS  (step 3)
# ─────────────────────────────────────────────

def save_user_interests(user: User, category_ids: list[int]) -> None:
    """
    Bulk-insert UserInterest rows for the given user.
    Assumes category_ids has already been validated (1–3 items, valid IDs).
    """
    existing_ids = set(
        Category.objects.filter(CategoryID__in=category_ids)
        .values_list('CategoryID', flat=True)
    )
    invalid = set(category_ids) - existing_ids
    if invalid:
        raise ValueError(f"Invalid category IDs: {invalid}")

    with transaction.atomic():
        UserInterest.objects.bulk_create([
            UserInterest(User=user, Category_id=cid)
            for cid in category_ids
        ])


# ─────────────────────────────────────────────
# SIGNIN
# ─────────────────────────────────────────────

def authenticate_user(email: str, raw_password: str) -> User:
    """
    Verify credentials and return the User.
    Always raises the same generic message whether email or password is wrong
    so attackers can't tell which one failed.
    """
    try:
        user = User.objects.select_related('Role').get(Email__iexact=email)  # 🆕 case-insensitive lookup
    except User.DoesNotExist:
        raise ValueError("Email or password is incorrect.")

    if not user.check_password(raw_password):
        raise ValueError("Email or password is incorrect.")

    return user


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD  (step 1 — request OTP)
# ─────────────────────────────────────────────

def initiate_password_reset(email: str) -> None:
    """
    Generate and send a password-reset OTP.
    Silently does nothing if the email is not registered —
    the view always returns the same success response to prevent
    email enumeration attacks.
    """
    from utils.redis_client import store_reset_otp
    from utils.email_sender import send_password_reset_email

    try:
        user = User.objects.get(Email__iexact=email)
    except User.DoesNotExist:
        return   # pretend success so attackers can't enumerate emails

    # Use the exact email stored in DB so all Redis keys and emails are consistent
    actual_email = user.Email
    otp = generate_otp()
    store_reset_otp(actual_email, otp)
    send_password_reset_email(actual_email, otp)


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD  (step 2 — verify OTP)
# ─────────────────────────────────────────────

def verify_reset_otp(email: str, submitted_otp: str) -> str:
    """
    Validate the reset OTP.
    On success: deletes the OTP from Redis, stores a short-lived
    reset token, and returns that token to the view.
    Raises ValueError on bad/expired OTP.
    """
    import uuid
    from utils.redis_client import (
        get_reset_otp, delete_reset_otp, store_reset_token,
    )

    stored_otp = get_reset_otp(email)

    if stored_otp is None:
        raise ValueError("OTP has expired. Please request a new one.")

    if stored_otp != submitted_otp:
        raise ValueError("Invalid OTP. Please try again.")

    delete_reset_otp(email)

    # Issue a one-time reset token valid for 15 minutes
    reset_token = str(uuid.uuid4())
    store_reset_token(reset_token, email)

    return reset_token


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD  (step 3 — set new password)
# ─────────────────────────────────────────────

def reset_password(reset_token: str, new_password: str) -> None:
    """
    Look up the reset token, find the user, update their password.
    Deletes the token from Redis so it can't be reused.
    Raises ValueError if token is expired/invalid or user not found.
    """
    from django.contrib.auth.hashers import make_password
    from utils.redis_client import get_reset_token, delete_reset_token

    email = get_reset_token(reset_token)

    if email is None:
        raise ValueError("Reset link has expired or is invalid. Please start over.")

    try:
        user = User.objects.get(Email__iexact=email)
    except User.DoesNotExist:
        raise ValueError("User not found.")

    user.Password = make_password(new_password)
    user.save(update_fields=['Password'])

    delete_reset_token(reset_token)
