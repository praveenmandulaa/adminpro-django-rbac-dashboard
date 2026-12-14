from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect

from apps.accounts.models import User
from apps.accounts.decorators import role_required


@login_required
def index(request):

    user = request.user

    if not user.is_active:
        raise PermissionDenied

    if user.is_super_admin:
        return redirect("dashboard:superadmin")

    if user.is_superuser:
        raise PermissionDenied

    if user.role == User.Role.ADMIN:
        return redirect("dashboard:admin")

    if user.role == User.Role.USER:
        return redirect("dashboard:user")

    raise PermissionDenied


@role_required(User.Role.SUPERADMIN)
def superadmin_dashboard(request):

    context = {
        "page_title": "Super Admin Dashboard",
        "total_users": User.objects.count(),
        "total_admins": User.objects.filter(
            role=User.Role.ADMIN
        ).count(),
        "normal_users": User.objects.filter(
            role=User.Role.USER
        ).count(),
        "active_users": User.objects.filter(
            is_active=True
        ).count(),
    }

    return render(
        request,
        "dashboard/superadmin.html",
        context
    )


@role_required(User.Role.ADMIN)
def admin_dashboard(request):

    users = User.objects.filter(
        role=User.Role.USER,
        is_superuser=False,
        is_staff=False
    )

    context = {
        "page_title": "Admin Dashboard",
        "total_users": users.count(),
        "active_users": users.filter(
            is_active=True
        ).count(),
    }

    return render(
        request,
        "dashboard/admin.html",
        context
    )


@role_required(User.Role.USER)
def user_dashboard(request):

    context = {
        "page_title": "User Dashboard",
    }

    return render(
        request,
        "dashboard/user.html",
        context
    )
