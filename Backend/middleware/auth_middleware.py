import jwt
import os
from django.conf import settings
from django.http import JsonResponse

from apps.user_management.models import User

# ── Exact public paths — skip auth for these specific endpoints ───────────────
# These are matched exactly so no typo can accidentally exempt a wider prefix.
EXEMPT_EXACT = {
    '/auth/signup/',
    '/auth/verify-otp/',
    '/auth/categories/',
    '/auth/signin/',
    '/auth/interests/',
    '/auth/nationalities/',               # signup dropdown — no token needed
    '/auth/forgot-password/',             # step 1 — request reset OTP
    '/auth/forgot-password/verify-otp/',  # step 2 — verify reset OTP
    '/auth/reset-password/',              # step 3 — set new password
}

# ── Prefix public paths — all sub-routes under these prefixes are public ──────
# Use a tuple (not a set) so startswith() works correctly on all sub-paths.
EXEMPT_PREFIXES = (
    '/explore/',   # homepage content — ALL sub-routes are public, no token needed
)

# Soft-auth paths — token is optional, never blocks the request
SOFT_AUTH_PATH_PREFIXES = (
    '/places/',
    '/events/',
)


class AuthMiddleware:
    """
    Decodes the JWT Bearer token and attaches the User instance
    to request.app_user.

    Three behaviours:
    1. EXEMPT paths      → request.app_user = None, no token check at all.
    2. SOFT-AUTH paths   → try to decode token; on missing/invalid token
                           set request.app_user = None and continue (no 401).
    3. All other paths   → token is REQUIRED; return 401 if missing or invalid.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Always skip Django's own admin and favicon
        if request.path.startswith('/admin/') or request.path == '/favicon.ico':
            request.app_user = None
            return self.get_response(request)

        # ── Media files — browsers never send Authorization headers on <img> src
        # requests, so pass through without any token check.
        if request.path.startswith(settings.MEDIA_URL):
            request.app_user = None
            return self.get_response(request)

        # EXEMPT — exact path match (e.g. /auth/signup/)
        if request.path in EXEMPT_EXACT:
            request.app_user = None
            return self.get_response(request)

        # EXEMPT — prefix match (e.g. /explore/places/, /explore/search/)
        if request.path.startswith(EXEMPT_PREFIXES):
            request.app_user = None
            return self.get_response(request)

        # SOFT-AUTH paths — try to decode but never block
        if request.path.startswith(SOFT_AUTH_PATH_PREFIXES):
            request.app_user = self._try_decode(request)
            return self.get_response(request)

        # PROTECTED paths — token is required
        auth_header = request.headers.get('Authorization', '')

        if not auth_header.startswith('Bearer '):
            return JsonResponse(
                {'detail': 'Authentication credentials were not provided.'},
                status=401,
            )

        token = auth_header.split(' ', 1)[1]

        try:
            secret = getattr(settings, 'SIMPLE_JWT', {}).get('SIGNING_KEY', settings.SECRET_KEY)
            payload = jwt.decode(token, secret, algorithms=['HS256'])
            user_id = payload.get('user_id')
            user    = User.objects.select_related('Role').get(pk=user_id)
            request.app_user = user

        except jwt.ExpiredSignatureError:
            return JsonResponse({'detail': 'Token has expired.'}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({'detail': 'Invalid token.'}, status=401)
        except User.DoesNotExist:
            return JsonResponse({'detail': 'User not found.'}, status=401)

        return self.get_response(request)

    # ── Helper ────────────────────────────────────────────────────────────────

    def _try_decode(self, request) -> 'User | None':
        """
        Silently attempt to decode a Bearer token.
        Returns the User instance on success, None on any failure.
        """
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ', 1)[1]
        try:
            secret = getattr(settings, 'SIMPLE_JWT', {}).get('SIGNING_KEY', settings.SECRET_KEY)
            payload = jwt.decode(token, secret, algorithms=['HS256'])
            user_id = payload.get('user_id')
            return User.objects.select_related('Role').get(pk=user_id)
        except Exception:
            return None
