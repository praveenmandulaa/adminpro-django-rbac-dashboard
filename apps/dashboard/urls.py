from django.urls import path

from . import views


app_name = "dashboard"

urlpatterns = [
    path(
        "",
        views.index,
        name="index"
    ),

    path(
        "superadmin/",
        views.superadmin_dashboard,
        name="superadmin"
    ),

    path(
        "admin/",
        views.admin_dashboard,
        name="admin"
    ),

    path(
        "user/",
        views.user_dashboard,
        name="user"
    ),
]
