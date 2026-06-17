from rest_framework.permissions import BasePermission


class IsRegularUser(BasePermission):
    """Allows access only to authenticated users with RoleID = 2."""
    message = "Access restricted to regular users."

    def has_permission(self, request, view):
        user = getattr(request, 'app_user', None)
        return user is not None and user.Role_id == 2


class IsAdminUser(BasePermission):
    """Allows access only to authenticated users with RoleID = 1."""
    message = "Access restricted to administrators."

    def has_permission(self, request, view):
        user = getattr(request, 'app_user', None)
        return user is not None and user.Role_id == 1


class IsAuthenticatedAppUser(BasePermission):
    """Allows access to any authenticated user regardless of role."""
    message = "Authentication required."

    def has_permission(self, request, view):
        return getattr(request, 'app_user', None) is not None
