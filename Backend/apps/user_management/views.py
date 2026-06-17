from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Category, User, UserInterest, Nationality
from .serializers import (
    SignupSerializer,
    OTPVerifySerializer,
    CategorySerializer,
    InterestSerializer,
    SigninSerializer,
    NationalitySerializer,
    ForgotPasswordSerializer,       # 🆕 ADDED
    ForgotPasswordOTPSerializer,    # 🆕 ADDED
    ResetPasswordSerializer,        # 🆕 ADDED
)
from .services import (
    initiate_signup,
    verify_otp_and_create_user,
    save_user_interests,
    authenticate_user,
    initiate_password_reset,        # 🆕 ADDED
    verify_reset_otp,               # 🆕 ADDED
    reset_password,                 # 🆕 ADDED
)

import jwt
import logging
from django.conf import settings
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)

from rest_framework_simplejwt.tokens import RefreshToken

def _get_tokens(user: User) -> dict:
    """Generate JWT access + refresh tokens for a user using simplejwt."""
    refresh = RefreshToken.for_user(user)

    # Add custom claims
    refresh['username'] = user.Username
    refresh['role_id'] = user.Role_id

    return {
        'access':  str(refresh.access_token),
        'refresh': str(refresh),
    }


# ─────────────────────────────────────────────
# NATIONALITY LIST  (signup helper)
# ─────────────────────────────────────────────

class NationalityListView(APIView):
    """
    GET /auth/nationalities/
    Returns all nationalities for the signup dropdown.
    No authentication required.
    """

    def get(self, request):
        nationalities = Nationality.objects.all().order_by('Nationality_Name')
        serializer = NationalitySerializer(nationalities, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


# ─────────────────────────────────────────────
# STEP 1 — Signup form
# ─────────────────────────────────────────────

class SignupView(APIView):
    """
    POST /auth/signup/
    Accepts user registration data, caches it, sends OTP email.
    """

    def post(self, request):
        if 'email' in request.data:
            mutable_data = request.data.copy()
            mutable_data['email'] = str(mutable_data['email']).lower().strip()
            print(f"DEBUG [views.py] - Arrival from Request: {mutable_data['email']}")
            serializer = SignupSerializer(data=mutable_data)
        else:
            serializer = SignupSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user_data = serializer.get_user_data()

        try:
            initiate_signup(user_data)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.exception("initiate_signup failed for %s", user_data.get("email", "?"))
            detail = str(e) if settings.DEBUG else "Failed to send verification email. Please try again."
            return Response({"detail": detail}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response(
            {"detail": "Verification code sent to your email."},
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────
# STEP 2 — OTP verification
# ─────────────────────────────────────────────

class OTPVerifyView(APIView):
    """
    POST /auth/verify-otp/
    Validates OTP → creates user in DB → returns tokens so the
    frontend can call the interests endpoint.
    """

    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        otp   = serializer.validated_data['otp']

        try:
            user = verify_otp_and_create_user(email, otp)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        tokens = _get_tokens(user)

        return Response(
            {
                "detail": "Email verified. Please select your interests.",
                "user_id": user.pk,
                **tokens,
            },
            status=status.HTTP_201_CREATED,
        )


# ─────────────────────────────────────────────
# STEP 3 — Interest selection
# ─────────────────────────────────────────────

class CategoryListView(APIView):
    """
    GET /auth/categories/
    Returns all available categories for the interest-selection page.
    """

    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class InterestView(APIView):
    """
    POST /auth/interests/
    Saves category choices for the newly registered user.
    Expects: { "user_id": <int>, "category_ids": [1, 3, 5] }
    """

    def post(self, request):
        serializer = InterestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user_id      = request.data.get('user_id')
        category_ids = serializer.validated_data['category_ids']

        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)

        if UserInterest.objects.filter(User=user).exists():
            return Response(
                {"detail": "Interests already saved. You cannot change them from this page."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            save_user_interests(user, category_ids)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {"detail": "Interests saved. Welcome to Kemet!"},
            status=status.HTTP_201_CREATED,
        )


# ─────────────────────────────────────────────
# SIGNIN
# ─────────────────────────────────────────────

class SigninView(APIView):
    """
    POST /auth/signin/
    Authenticates the user and returns:
      - JWT tokens
      - redirect_to: 'home' (RoleID=2) or 'admin' (RoleID=1)
    """

    def post(self, request):
        serializer = SigninSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email    = serializer.validated_data['email']
        password = serializer.validated_data['password']

        try:
            user = authenticate_user(email, password)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)

        tokens      = _get_tokens(user)
        redirect_to = 'admin' if user.Role_id == 1 else 'home'

        return Response(
            {
                "redirect_to": redirect_to,
                "user_id":     user.pk,
                "name":        user.Username,
                **tokens,
            },
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD — STEP 1: Request OTP
# ─────────────────────────────────────────────

class ForgotPasswordView(APIView):
    """
    POST /auth/forgot-password/
    User submits their email. If it exists, an OTP is sent.
    """

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']

        # 1. Safer User Lookup
        user = User.objects.filter(Email__iexact=email).first()
        if not user:
            return Response(
                {"detail": "User with this email not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # 2. Extract necessary utilities
        from utils.otp_generator import generate_otp
        from utils.redis_client import store_reset_otp
        from utils.email_sender import send_password_reset_email

        # 3. Create, Save OTP & Send Email with robust error boundaries
        actual_email = user.Email
        user_pk = user.pk  # Strict PK reference as requested
        
        otp = generate_otp()
        
        import redis
        import smtplib
        try:
            # Redis boundary
            store_reset_otp(actual_email, otp)
            
            # SMTP boundary
            send_password_reset_email(actual_email, otp)
        except redis.exceptions.ConnectionError as e:
            print(f"Redis ConnectionError for user PK {user_pk}:", e)
            return Response(
                {"error": "Service temporarily unavailable. Please try again later."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except smtplib.SMTPException as e:
            print(f"SMTPException for user PK {user_pk}:", e)
            return Response(
                {"error": "Email service error. Please contact support."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            print(f"Server Error (SMTP/Other) for user PK {user_pk}:", e)
            return Response(
                {"error": "Failed to send reset email due to server error. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(
            {"detail": "If this email is registered, a reset code has been sent."},
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD — STEP 2: Verify OTP
# ─────────────────────────────────────────────

class ForgotPasswordOTPView(APIView):
    """
    POST /auth/forgot-password/verify-otp/
    User submits their email + the OTP they received.
    On success returns a short-lived reset_token for step 3.
    """

    def post(self, request):
        serializer = ForgotPasswordOTPSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        otp   = serializer.validated_data['otp']

        try:
            reset_token = verify_reset_otp(email, otp)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {
                "detail": "OTP verified. You may now set a new password.",
                "reset_token": reset_token,
            },
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────
# 🆕 FORGOT PASSWORD — STEP 3: Set New Password
# ─────────────────────────────────────────────

class ResetPasswordView(APIView):
    """
    POST /auth/reset-password/
    User submits the reset_token (from step 2) + new_password + confirm_password.
    On success the password is updated and the token is deleted.
    """

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        token        = serializer.validated_data['reset_token']
        new_password = serializer.validated_data['new_password']

        try:
            reset_password(token, new_password)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {"detail": "Password reset successfully. You can now sign in with your new password."},
            status=status.HTTP_200_OK,
        )
