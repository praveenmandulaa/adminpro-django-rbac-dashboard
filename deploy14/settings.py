import os
from importlib import import_module
from django.core.exceptions import ImproperlyConfigured
base = import_module(os.environ['ADMINPRO_BASE_SETTINGS'])
globals().update({k:getattr(base,k) for k in dir(base) if k.isupper()})
DATABASES = {'default': {'ENGINE':'django.db.backends.postgresql','NAME':os.environ['POSTGRES_DB'],'USER':os.environ['POSTGRES_USER'],'PASSWORD':os.environ['POSTGRES_PASSWORD'],'HOST':'db','PORT':'5432','CONN_MAX_AGE':60}}
STATIC_ROOT='/vol/static'
MEDIA_ROOT='/vol/media'
DEBUG=False
if os.environ.get('ADMINPRO_PRODUCTION') != '1':
    # Loopback-only HTTP smoke environment, never public deployment.
    SECRET_KEY=os.environ['ADMINPRO_SECRET_KEY']
    ALLOWED_HOSTS=['localhost','127.0.0.1']
    SECURE_SSL_REDIRECT=False
    SESSION_COOKIE_SECURE=False
    CSRF_COOKIE_SECURE=False
    SECURE_HSTS_SECONDS=0
else:
    SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
ROOT_URLCONF='deploy14.urls'
