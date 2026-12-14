import os
from django.core.exceptions import ImproperlyConfigured

def configure(s):
    production = os.getenv('ADMINPRO_PRODUCTION', '0') == '1'
    s['ADMINPRO_PRODUCTION'] = production
    s['SECURE_CONTENT_TYPE_NOSNIFF'] = True
    s['X_FRAME_OPTIONS'] = 'DENY'
    s['SECURE_REFERRER_POLICY'] = 'same-origin'
    s['SESSION_COOKIE_HTTPONLY'] = True
    s['SESSION_COOKIE_SAMESITE'] = 'Lax'
    s['CSRF_COOKIE_SAMESITE'] = 'Lax'
    s['MIDDLEWARE'] = list(s['MIDDLEWARE'])
    for item in ['apps.hardening.middleware.SecurityHeaders', 'apps.hardening.middleware.LoginLimit']:
        if item not in s['MIDDLEWARE']: s['MIDDLEWARE'].append(item)
    s['ADMINPRO_LOGIN_LIMIT'] = 20
    s['ADMINPRO_CSP_ENFORCE'] = os.getenv('ADMINPRO_CSP_ENFORCE') == '1'
    s['CACHES'] = dict(s.get('CACHES', {'default': {'BACKEND':'django.core.cache.backends.locmem.LocMemCache'}}))
    redis = os.getenv('ADMINPRO_REDIS_URL')
    s['CACHES']['hardening'] = {'BACKEND':'django.core.cache.backends.redis.RedisCache','LOCATION':redis} if redis else {'BACKEND':'django.core.cache.backends.locmem.LocMemCache','LOCATION':'adminpro-hardening'}
    rest = dict(s.get('REST_FRAMEWORK', {}))
    rest['DEFAULT_THROTTLE_CLASSES'] = list(dict.fromkeys([*rest.get('DEFAULT_THROTTLE_CLASSES', []), 'rest_framework.throttling.AnonRateThrottle', 'rest_framework.throttling.UserRateThrottle']))
    rest['DEFAULT_THROTTLE_RATES'] = {**rest.get('DEFAULT_THROTTLE_RATES', {}), 'anon':'120/min','user':'600/min'}
    if production:
        secret = os.getenv('ADMINPRO_SECRET_KEY','')
        hosts = [x.strip() for x in os.getenv('ADMINPRO_ALLOWED_HOSTS','').split(',') if x.strip()]
        if len(secret)<50 or len(set(secret))<5 or not hosts or '*' in hosts or not redis:
            raise ImproperlyConfigured('Production requires strong ADMINPRO_SECRET_KEY, explicit ADMINPRO_ALLOWED_HOSTS and ADMINPRO_REDIS_URL.')
        s.update(DEBUG=False, SECRET_KEY=secret, ALLOWED_HOSTS=hosts, SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True, SECURE_SSL_REDIRECT=True, SECURE_HSTS_SECONDS=3600)
        s['CSRF_TRUSTED_ORIGINS'] = [x.strip() for x in os.getenv('ADMINPRO_CSRF_ORIGINS','').split(',') if x.strip()]
        validators = [dict(v) for v in s.get('AUTH_PASSWORD_VALIDATORS', [])]
        for v in validators:
            if v['NAME'].endswith('MinimumLengthValidator'): v['OPTIONS'] = {**v.get('OPTIONS',{}),'min_length':12}
        if not any(v['NAME'].endswith('MinimumLengthValidator') for v in validators): validators.append({'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':12}})
        s['AUTH_PASSWORD_VALIDATORS'] = validators
        # DRF built-in throttles use the default cache; share it across workers.
        s['CACHES']['default'] = s['CACHES']['hardening'].copy()
    s['REST_FRAMEWORK'] = rest
