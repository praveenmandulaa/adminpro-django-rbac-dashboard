from django.urls import path

from .views import CustomLoginView, CustomLogoutView


app_name = "accounts"

urlpatterns = [
    path(
        "login/",
        CustomLoginView.as_view(),
        name="login"
    ),

    path(
        "logout/",
        CustomLogoutView.as_view(),
        name="logout"
    ),
]

from . import user_views

urlpatterns += [
    path("users/", user_views.user_list, name="user_list"),
    path("users/create/", user_views.user_create, name="user_create"),
    path("users/<int:pk>/", user_views.user_detail, name="user_detail"),
    path("users/<int:pk>/edit/", user_views.user_update, name="user_update"),
    path("users/<int:pk>/delete/", user_views.user_delete, name="user_delete"),
    path("users/<int:pk>/status/", user_views.user_status, name="user_status"),
]

from . import profile_views
urlpatterns += [
    path("profile/", profile_views.profile, name="profile"),
    path("profile/picture/remove/", profile_views.remove_picture, name="profile_remove_picture"),
]

from . import role_views
urlpatterns += [
    path('roles/', role_views.role_list, name='role_list'),
    path('roles/create/', role_views.role_edit, name='role_create'),
    path('roles/<int:pk>/edit/', role_views.role_edit, name='role_edit'),
    path('roles/<int:pk>/delete/', role_views.role_delete, name='role_delete'),
    path('users/<int:pk>/roles/', role_views.role_assign, name='role_assign'),
    path('workspace-report/', role_views.workspace_report, name='workspace_report'),
]
