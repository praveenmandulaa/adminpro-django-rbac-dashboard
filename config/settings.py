
"""
Django settings for Django RBAC CRUD Dashboard.

Framework: Django 5.2 LTS
Database: PostgreSQL
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# ==========================================================
# BASE DIRECTORY
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


# ==========================================================
# SECURITY CONFIGURATION
# ==========================================================

SECRET_KEY = os.environ["SECRET_KEY"]

DEBUG = os.getenv("DEBUG", "False").lower() == "true"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]


# ==========================================================
# APPLICATION DEFINITION
# ==========================================================

INSTALLED_APPS = [
    'apps.business',
    
    # Django built-in applications
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party applications
    "rest_framework",
    "django_filters",
    "drf_spectacular",

    # Custom applications
    "apps.accounts.apps.AccountsConfig",
    "apps.dashboard.apps.DashboardConfig",
    "apps.employees.apps.EmployeesConfig",
    "apps.departments.apps.DepartmentsConfig",
    "apps.projects.apps.ProjectsConfig",
    "apps.auditlogs.apps.AuditlogsConfig",
]


# ==========================================================
# MIDDLEWARE
# ==========================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ==========================================================
# URL CONFIGURATION
# ==========================================================

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"

ASGI_APPLICATION = "config.asgi.application"


# ==========================================================
# TEMPLATE CONFIGURATION
# ==========================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [
            BASE_DIR / "templates",
        ],

        "APP_DIRS": True,

        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ==========================================================
# DATABASE CONFIGURATION - POSTGRESQL
# ==========================================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["DB_NAME"],
        "USER": os.environ["DB_USER"],
        "PASSWORD": os.environ["DB_PASSWORD"],
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}


# ==========================================================
# PASSWORD VALIDATION
# ==========================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# ==========================================================
# INTERNATIONALIZATION
# ==========================================================

LANGUAGE_CODE = "en-us"

TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = True


# ==========================================================
# STATIC FILES
# ==========================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"


# ==========================================================
# MEDIA FILES
# ==========================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# ==========================================================
# DEFAULT PRIMARY KEY
# ==========================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ==========================================================
# CUSTOM USER MODEL
# ==========================================================

# Enable after implementing the custom User model in Phase 3.
AUTH_USER_MODEL = "accounts.User"
# Authentication redirects

LOGIN_URL = "accounts:login"

LOGIN_REDIRECT_URL = "dashboard:index"

LOGOUT_REDIRECT_URL = "accounts:login"


# ==========================================================
# DJANGO REST FRAMEWORK
# ==========================================================

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],

    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],

    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],

    "DEFAULT_PAGINATION_CLASS": (
        "rest_framework.pagination.PageNumberPagination"
    ),

    "PAGE_SIZE": 10,

    "DEFAULT_SCHEMA_CLASS": (
        "drf_spectacular.openapi.AutoSchema"
    ),
}


# ==========================================================
# SWAGGER / OPENAPI CONFIGURATION
# ==========================================================

SPECTACULAR_SETTINGS = {
    "TITLE": "Django RBAC CRUD Dashboard API",
    "DESCRIPTION": (
        "Role-based management system with user, employee, "
        "department and project management APIs."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# Phase 10 API settings
from apps.api.settings import API_REST_FRAMEWORK, API_SIMPLE_JWT
for _app in ('apps.api','rest_framework','django_filters','drf_spectacular','rest_framework_simplejwt.token_blacklist'):
    if _app not in INSTALLED_APPS: INSTALLED_APPS = [*INSTALLED_APPS, _app]
REST_FRAMEWORK = {**globals().get('REST_FRAMEWORK', {}), **API_REST_FRAMEWORK}
SIMPLE_JWT = {**globals().get('SIMPLE_JWT', {}), **API_SIMPLE_JWT}
SPECTACULAR_SETTINGS = {**globals().get('SPECTACULAR_SETTINGS', {}), 'TITLE':'AdminPro API','VERSION':'1.0.0','SERVE_PERMISSIONS':['rest_framework.permissions.AllowAny']}

# Phase 11 audit settings
INSTALLED_APPS = [*INSTALLED_APPS, 'apps.audit.apps.AuditConfig']
MIDDLEWARE = [*MIDDLEWARE, 'apps.audit.middleware.AuditMiddleware']

# Phase 12 notifications
INSTALLED_APPS = [*INSTALLED_APPS, 'apps.notifications.apps.NotificationsConfig']

# Phase 13 hardening
INSTALLED_APPS = [*INSTALLED_APPS, 'apps.hardening']
from apps.hardening.configuration import configure as configure_hardening
configure_hardening(globals())
