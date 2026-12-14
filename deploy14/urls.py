from django.urls import path, include
from django.http import JsonResponse
from django.db import connection
from django.core.cache import caches
from config import urls as original

def health(request):
    try:
        with connection.cursor() as cursor: cursor.execute('SELECT 1')
        caches['hardening'].set('deployment-health', 'ok', 10)
        if caches['hardening'].get('deployment-health') != 'ok': raise RuntimeError()
    except Exception: return JsonResponse({'status':'unavailable'},status=503)
    return JsonResponse({'status':'ok'})
urlpatterns=[path('healthz/',health),path('',include(original))]
for name in ('handler400','handler403','handler404','handler500'):
    if hasattr(original,name): globals()[name]=getattr(original,name)
