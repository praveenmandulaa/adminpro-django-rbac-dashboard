from django import template
from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.core.exceptions import PermissionDenied

register = template.Library()


@register.inclusion_tag(
    "partials/dashboard_overview.html",
    takes_context=True
)
def dashboard_overview(context):

    request = context["request"]
    current_user = request.user

    User = get_user_model()

    # Authentication and active account validation
    if (
        not current_user.is_authenticated
        or not current_user.is_active
    ):
        raise PermissionDenied

    role = str(current_user.role).upper()

    result = {
        "current_user": current_user,
        "role": role,
        "show_analytics": False,
        "cards": [],
    }

    # ==========================================
    # SUPER ADMIN DASHBOARD
    # ==========================================

    if (
        role == "SUPERADMIN"
        and current_user.is_superuser
        and current_user.is_staff
    ):

        queryset = User.objects.all()

        stats = queryset.aggregate(
            total=Count("id"),
            admins=Count("id", filter=Q(role__iexact="ADMIN")),
            users=Count("id", filter=Q(role__iexact="USER")),
            superadmins=Count(
                "id",
                filter=Q(role__iexact="SUPERADMIN")
            ),
            active=Count("id", filter=Q(is_active=True)),
        )

        result.update({
            "heading": "Super Admin Dashboard",
            "description": (
                "Manage your organization, users and permissions."
            ),
            "show_analytics": True,
            "cards": [
                {
                    "label": "Total Users",
                    "value": stats["total"],
                    "icon": "users",
                    "description": "Registered accounts",
                },
                {
                    "label": "Administrators",
                    "value": stats["admins"],
                    "icon": "shield-check",
                    "description": "Administrator accounts",
                },
                {
                    "label": "Normal Users",
                    "value": stats["users"],
                    "icon": "user-round",
                    "description": "Standard user accounts",
                },
                {
                    "label": "Active Users",
                    "value": stats["active"],
                    "icon": "activity",
                    "description": "Enabled accounts",
                },
            ],
            "chart_data": {
                "role_labels": [
                    "Super Admin",
                    "Admin",
                    "User",
                ],
                "role_counts": [
                    stats["superadmins"],
                    stats["admins"],
                    stats["users"],
                ],
                "status_counts": [
                    stats["active"],
                    stats["total"] - stats["active"],
                ],
            },
            "recent_users": queryset.order_by(
                "-date_joined"
            )[:5],
        })

    # ==========================================
    # ADMIN DASHBOARD
    # ==========================================

    elif (
        role == "ADMIN"
        and not current_user.is_superuser
        and not current_user.is_staff
    ):

        queryset = User.objects.filter(
            role__iexact="USER",
            is_superuser=False,
            is_staff=False,
        )

        stats = queryset.aggregate(
            total=Count("id"),
            active=Count("id", filter=Q(is_active=True)),
        )

        result.update({
            "heading": "Admin Dashboard",
            "description": (
                "Manage daily operations and standard users."
            ),
            "show_analytics": True,
            "cards": [
                {
                    "label": "Normal Users",
                    "value": stats["total"],
                    "icon": "users",
                    "description": "Standard user accounts",
                },
                {
                    "label": "Active Users",
                    "value": stats["active"],
                    "icon": "activity",
                    "description": "Enabled user accounts",
                },
                {
                    "label": "Inactive Users",
                    "value": stats["total"] - stats["active"],
                    "icon": "user-round",
                    "description": "Disabled user accounts",
                },
            ],
            "chart_data": {
                "role_labels": ["Normal Users"],
                "role_counts": [stats["total"]],
                "status_counts": [
                    stats["active"],
                    stats["total"] - stats["active"],
                ],
            },
            "recent_users": queryset.order_by(
                "-date_joined"
            )[:5],
        })

    # ==========================================
    # NORMAL USER DASHBOARD
    # ==========================================

    elif (
        role == "USER"
        and not current_user.is_superuser
        and not current_user.is_staff
    ):

        result.update({
            "heading": "User Dashboard",
            "description": (
                "Access your personal workspace and account."
            ),
            "cards": [
                {
                    "label": "Account Role",
                    "value": current_user.get_role_display(),
                    "icon": "user-round",
                    "description": "Your assigned system role",
                },
                {
                    "label": "Account Status",
                    "value": (
                        "Active"
                        if current_user.is_active
                        else "Inactive"
                    ),
                    "icon": "shield-check",
                    "description": "Current account status",
                },
            ],
        })

    # ==========================================
    # INVALID ROLE OR PERMISSION CONFIGURATION
    # ==========================================

    else:
        raise PermissionDenied

    return result
