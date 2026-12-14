import hashlib
import logging
from django.conf import settings
from django.core.cache import caches
from django.http import HttpResponse
from django.utils.cache import add_never_cache_headers

logger = logging.getLogger(__name__)

class LoginLimit:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        if request.method == 'POST' and request.path_info.rstrip('/') in ('/accounts/login','/admin/login','/api/auth/login','/api/v1/auth/login'):
            key = 'login:' + hashlib.sha256(request.META.get('REMOTE_ADDR','unknown').encode()).hexdigest()
            cache = caches['hardening']
            try:
                cache.add(key, 0, timeout=60)
                try: count = cache.incr(key)
                except ValueError:
                    cache.add(key, 0, timeout=60); count = cache.incr(key)
            except Exception:
                logger.error('Login rate limit cache unavailable')
                return HttpResponse('Authentication temporarily unavailable.', status=503)
            if count > settings.ADMINPRO_LOGIN_LIMIT:
                response = HttpResponse('Too many login attempts. Try again shortly.', status=429)
                response['Retry-After'] = '60'
                add_never_cache_headers(response)
                return response
        return self.get_response(request)

class SecurityHeaders:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault('Permissions-Policy','camera=(), microphone=(), geolocation=()')
        policy = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
        header = 'Content-Security-Policy' if settings.ADMINPRO_CSP_ENFORCE else 'Content-Security-Policy-Report-Only'
        response.setdefault(header, policy)
        if getattr(request,'user',None) and request.user.is_authenticated: add_never_cache_headers(response)
        return response
