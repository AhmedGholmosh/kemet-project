from django.urls import path
from .views import (
    SignupView,
    OTPVerifyView,
    CategoryListView,
    InterestView,
    SigninView,
    NationalityListView,
    ForgotPasswordView,       # 🆕 ADDED
    ForgotPasswordOTPView,    # 🆕 ADDED
    ResetPasswordView,        # 🆕 ADDED
)

urlpatterns = [
    # ── Registration flow ──────────────────────────────
    path('signup/',        SignupView.as_view(),         name='signup'),        # step 1
    path('verify-otp/',    OTPVerifyView.as_view(),      name='verify-otp'),    # step 2
    path('categories/',    CategoryListView.as_view(),   name='categories'),    # step 3 helper
    path('interests/',     InterestView.as_view(),       name='interests'),     # step 3

    # ── Lookup helpers (public, no auth needed) ────────
    path('nationalities/', NationalityListView.as_view(), name='nationalities'),  # signup dropdown

    # ── Authentication ─────────────────────────────────
    path('signin/',        SigninView.as_view(),          name='signin'),

    # ── Forgot password flow ───────────────────────────        🆕 ADDED
    path('forgot-password/',            ForgotPasswordView.as_view(),    name='forgot-password'),       # step 1
    path('forgot-password/verify-otp/', ForgotPasswordOTPView.as_view(), name='forgot-password-otp'),   # step 2
    path('reset-password/',             ResetPasswordView.as_view(),     name='reset-password'),        # step 3
]
