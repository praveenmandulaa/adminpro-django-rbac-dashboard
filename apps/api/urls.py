from django.urls import path, include
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from . import views
router=DefaultRouter()
for prefix,view in [('users',views.Users),('departments',views.Departments),('employees',views.Employees),('projects',views.Projects)]: router.register(prefix,view,basename=prefix)
urlpatterns=[path('auth/login/',views.Login.as_view()),path('auth/refresh/',views.Refresh.as_view()),path('auth/logout/',views.Logout.as_view()),path('profile/',views.Profile.as_view()),path('profile/password/',views.Password.as_view()),path('schema/',SpectacularAPIView.as_view(),name='phase10-schema'),path('docs/',SpectacularSwaggerView.as_view(url_name='phase10-schema')),path('',include(router.urls))]

# Phase 12 notifications
from apps.notifications import api as notification_api
urlpatterns = [path('notifications/', notification_api.Listing.as_view()), path('notifications/<int:pk>/state/', notification_api.State.as_view()), path('notifications/read-all/', notification_api.AllRead.as_view()), *urlpatterns]
