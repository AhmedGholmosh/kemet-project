from rest_framework import serializers
from django.contrib.auth.hashers import make_password

from .models import User, Category, Nationality
from .validators import (
    validate_password_strength,
    validate_otp_format,
    validate_interests_count,
    validate_username,
)


# ─────────────────────────────────────────────
# NATIONALITY
# ─────────────────────────────────────────────

class NationalitySerializer(serializers.ModelSerializer):
    """Used to return the list of nationalities for the signup dropdown."""
    class Meta:
        model  = Nationality
        fields = ['NationalityID', 'Nationality_Name']


# ─────────────────────────────────────────────
# SIGNUP
# ─────────────────────────────────────────────

class SignupSerializer(serializers.Serializer):
    username         = serializers.CharField(max_length=150)
    first_name       = serializers.CharField(max_length=255, min_length=2)
    last_name        = serializers.CharField(max_length=255, min_length=2)
    email            = serializers.EmailField(max_length=255)
    password         = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    birth_date       = serializers.DateField(required=False, allow_null=True)
    nationality_id   = serializers.IntegerField(required=False, allow_null=True)

    def validate_password(self, value):
        validate_password_strength(value)
        return value

    def validate_username(self, value):
        validate_username(value)
        if User.objects.filter(Username=value).exists():
            raise serializers.ValidationError("This name is already taken.")
        return value

    def validate_email(self, value):
        value = value.lower()   # 🆕 normalize email to lowercase
        if User.objects.filter(Email=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate_nationality_id(self, value):
        if value is not None:
            if not Nationality.objects.filter(NationalityID=value).exists():
                raise serializers.ValidationError("Invalid nationality selected.")
        return value

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return data

    def get_user_data(self) -> dict:
        """Return cleaned data ready to be cached in Redis (password hashed)."""
        data = self.validated_data
        return {
            'username':       data['username'],
            'first_name':     data['first_name'],
            'last_name':      data['last_name'],
            'email':          data['email'],
            'password':       make_password(data['password']),
            'date_of_birth':  str(data.get('birth_date', '')),
            'nationality_id': data.get('nationality_id'),
        }


# ─────────────────────────────────────────────
# OTP VERIFICATION
# ─────────────────────────────────────────────

class OTPVerifySerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp   = serializers.CharField(max_length=5, min_length=5)

    def validate_otp(self, value):
        validate_otp_format(value)
        return value

    def validate_email(self, value):   # 🆕 normalize email to lowercase
        return value.lower()


# ─────────────────────────────────────────────
# INTERESTS
# ─────────────────────────────────────────────

class CategorySerializer(serializers.ModelSerializer):
    """Used to return the list of available categories to the frontend."""
    class Meta:
        model  = Category
        fields = ['CategoryID', 'Name']


class InterestSerializer(serializers.Serializer):
    category_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
        min_length=3,
    )

    def validate_category_ids(self, value):
        validate_interests_count(value)
        return value


# ─────────────────────────────────────────────
# SIGNIN
# ─────────────────────────────────────────────

class SigninSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_email(self, value):   # 🆕 normalize email to lowercase
        return value.lower()


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD  (step 1 — request OTP)
# ─────────────────────────────────────────────

class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        # Intentionally does NOT raise an error if email is not found —
        # the view returns the same response either way to prevent email enumeration.
        return value


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD  (step 2 — verify OTP)
# ─────────────────────────────────────────────

class ForgotPasswordOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp   = serializers.CharField(max_length=5, min_length=5)

    def validate_otp(self, value):
        validate_otp_format(value)
        return value


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD  (step 3 — set new password)
# ─────────────────────────────────────────────

class ResetPasswordSerializer(serializers.Serializer):
    reset_token      = serializers.CharField()
    new_password     = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate_new_password(self, value):
        validate_password_strength(value)
        return value

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return data
