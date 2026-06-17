from django.core.mail import send_mail
from django.conf import settings


def send_otp_email(recipient_email: str, otp: str) -> None:
    """
    Send an OTP verification email to the user during signup.

    Args:
        recipient_email: The user's email address.
        otp: The 5-digit OTP string to send.
    """
    subject = "Your Kemet Verification Code"
    message = (
        f"Welcome to Kemet!\n\n"
        f"Your verification code is: {otp}\n\n"
        f"This code will expire in {settings.OTP_EXPIRY_SECONDS // 60} minutes.\n\n"
        f"If you did not request this, please ignore this email."
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        fail_silently=False,
    )


def send_password_reset_email(recipient_email: str, otp: str) -> None:
    """
    Send a password reset OTP email to the user.

    Args:
        recipient_email: The user's email address.
        otp: The 5-digit OTP string to send.
    """
    subject = "Kemet — Password Reset Code"
    message = (
        f"You requested to reset your Kemet password.\n\n"
        f"Your password reset code is: {otp}\n\n"
        f"This code will expire in {settings.OTP_EXPIRY_SECONDS // 60} minutes.\n\n"
        f"If you did not request this, please ignore this email. "
        f"Your password will not be changed."
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient_email],
        fail_silently=False,
    )
