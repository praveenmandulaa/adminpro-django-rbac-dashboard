from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import User


def role_required(*allowed_roles):

    def decorator(view_func):

        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):

            user = request.user

            if not user.is_active:
                raise PermissionDenied

            if user.is_super_admin:
                return view_func(request, *args, **kwargs)

            if (
                user.role == User.Role.SUPERADMIN
                or user.is_superuser
            ):
                raise PermissionDenied

            if user.role not in allowed_roles:
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def admin_required(view_func):
    return role_required(
        User.Role.ADMIN
    )(view_func)


def superadmin_required(view_func):
    return role_required(
        User.Role.SUPERADMIN
    )(view_func)

def permission_required(*permissions):

    def decorator(view_func):

        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):

            user = request.user

            if not user.is_active:
                raise PermissionDenied

            if user.is_super_admin:
                return view_func(request, *args, **kwargs)

            if (
                user.is_superuser
                or user.role == User.Role.SUPERADMIN
            ):
                raise PermissionDenied

            if not user.has_perms(permissions):
                raise PermissionDenied

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator

