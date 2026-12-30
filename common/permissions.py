from rest_framework import permissions


INTERNAL_ROLES = {
    'ADMIN',
    'PROGRAM_MANAGER',
    'PRODUCTION_MANAGER',
    'QUALITY_ENGINEER',
    'SUPPLY_CHAIN_MANAGER',
    'SUPPORT_ENGINEER',
    'DOCUMENT_CONTROLLER',
}

CUSTOMER_ROLES = {
    'CUSTOMER_ADMIN',
    'CUSTOMER_VIEWER',
}


class IsInternalUser(permissions.BasePermission):
    """Allow access only to authenticated internal Nexgile users."""

    message = 'This action is restricted to internal users.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_internal)


class IsAdminRole(permissions.BasePermission):
    """Allow access only to users with the ADMIN role or superuser flag."""

    message = 'Administrator privileges are required.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.is_superuser or user.role == 'ADMIN'))


class IsAdminOrReadOnly(permissions.BasePermission):
    """Read-only for authenticated users; write restricted to admins."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return user.is_superuser or user.role == 'ADMIN'


class IsInternalWriteOrCustomerReadOnly(permissions.BasePermission):
    """Internal users have read/write access; customer users have read-only access."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return user.is_internal


def make_role_permission(allowed_roles, allow_safe_for_authenticated=True):
    """Factory returning a DRF permission class restricted to specific roles."""

    class RolePermission(permissions.BasePermission):
        message = f"Requires one of the following roles: {', '.join(sorted(allowed_roles))}."

        def has_permission(self, request, view):
            user = request.user
            if not (user and user.is_authenticated):
                return False
            if allow_safe_for_authenticated and request.method in permissions.SAFE_METHODS:
                return True
            if user.is_superuser or user.role == 'ADMIN':
                return True
            return user.role in allowed_roles

    RolePermission.__name__ = f"RolePermission_{'_'.join(sorted(allowed_roles))}"
    return RolePermission


class CustomerScopedQuerysetMixin:
    """
    Filter viewset querysets so customer users only see records belonging to
    their own organization. Internal users see all records.
    """

    customer_org_field = 'customer_org'

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user or not user.is_authenticated:
            return qs.none()
        if user.is_internal or user.is_superuser:
            return qs
        if not user.organization_id:
            return qs.none()
        return qs.filter(**{self.customer_org_field: user.organization_id})
