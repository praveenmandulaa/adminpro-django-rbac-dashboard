from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('business/', include('apps.business.urls')),
    path(
        "",
        RedirectView.as_view(
            pattern_name="dashboard:index",
            permanent=False
        )
    ),

    path("admin/", admin.site.urls),

    path(
        "accounts/",
        include("apps.accounts.urls")
    ),

    path(
        "dashboard/",
        include("apps.dashboard.urls")
    ),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )

from django.urls import path, include
urlpatterns = [path("api/v1/", include("apps.api.urls")), *urlpatterns]

# Phase 11 audit routes
from django.urls import path, include
urlpatterns = [path('audit/', include('apps.audit.urls')), *urlpatterns]

# Phase 12 notifications
from django.urls import path, include
urlpatterns = [path('notifications/', include('apps.notifications.urls')), *urlpatterns]

# Phase 13 error handlers
from apps.hardening import errors as hardening_errors
handler400 = hardening_errors.bad_request
handler404 = hardening_errors.not_found
handler500 = hardening_errors.server_error

