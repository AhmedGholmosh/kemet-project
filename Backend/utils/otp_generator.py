import random
import string


def generate_otp(length: int = 5) -> str:
    """Generate a random numeric OTP of the given length."""
    return ''.join(random.choices(string.digits, k=length))
