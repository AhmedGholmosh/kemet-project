"""
apps/user_management/middleware.py

Decodes the JWT access token and attaches the User to request.app_user.

Add to settings.py MIDDLEWARE (after SecurityMiddleware):
    'apps.user_management.middleware.JWTAuthMiddleware',
"""

import jwt
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from ..user_management.models import User


class JWTAuthMiddleware(MiddlewareMixin):
    """
    Reads:  Authorization: Bearer <access_token>
    Sets:   request.app_user = User instance  (or None if invalid/missing)
    """

    def process_request(self, request):
        request.app_user = None

        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return

        token = auth_header.split(' ', 1)[1].strip()
        if not token:
            return

        try:
            secret = getattr(settings, 'SIMPLE_JWT', {}).get('SIGNING_KEY', settings.SECRET_KEY)
            payload  = jwt.decode(token, secret, algorithms=['HS256'])
            user_id  = payload.get('user_id')
            if user_id:
                request.app_user = (
                    User.objects
                    .select_related('Role')
                    .get(pk=user_id)
                )
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, User.DoesNotExist):
            request.app_user = None
