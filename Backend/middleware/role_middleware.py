from django.http import JsonResponse

# Paths that only admin (RoleID=1) can access
ADMIN_ONLY_PATHS = ('/dashboard/', '/admin/')

# Paths that only regular users (RoleID=2) can access
USER_ONLY_PATHS = ('/home/', '/favorites/')


class RoleMiddleware:
    """
    Must run AFTER AuthMiddleware (which populates request.app_user).

    - Admin-only paths  → block if role != 1
    - User-only paths   → block if role != 2
    - Everything else   → pass through

    NOTE: /admin/ is fully skipped — Django's built-in admin handles its own auth.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Let Django's admin handle itself completely
        if request.path.startswith('/admin/'):
            return self.get_response(request)

        user = getattr(request, 'app_user', None)

        # ── Admin-only guard ──────────────────────────────────
        if any(request.path.startswith(p) for p in ADMIN_ONLY_PATHS):
            if user is None or user.Role_id != 1:
                return JsonResponse(
                    {"detail": "Admin access required."},
                    status=403,
                )

        # ── Regular-user-only guard ───────────────────────────
        if any(request.path.startswith(p) for p in USER_ONLY_PATHS):
            if user is None or user.Role_id != 2:
                return JsonResponse(
                    {"detail": "Access restricted to regular users."},
                    status=403,
                )

        return self.get_response(request)
