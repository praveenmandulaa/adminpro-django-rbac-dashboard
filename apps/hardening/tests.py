from django.test import SimpleTestCase, RequestFactory, override_settings
from django.core.cache import caches
from django.http import HttpResponse
from .middleware import LoginLimit, SecurityHeaders
from .configuration import configure
from unittest.mock import patch
from django.core.exceptions import ImproperlyConfigured

class HardeningTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        caches['hardening'].clear()
    def test_headers(self):
        r=SecurityHeaders(lambda r:HttpResponse())(self.factory.get('/'))
        self.assertIn('Permissions-Policy',r)
        self.assertIn('Content-Security-Policy-Report-Only',r)
    @override_settings(ADMINPRO_LOGIN_LIMIT=2)
    def test_login_limit(self):
        m=LoginLimit(lambda r:HttpResponse())
        for _ in range(2): self.assertEqual(m(self.factory.post('/accounts/login/')).status_code,200)
        self.assertEqual(m(self.factory.post('/accounts/login/')).status_code,429)
        self.assertEqual(m(self.factory.get('/accounts/login/')).status_code,200)
    def test_production_requires_configuration(self):
        with patch.dict('os.environ',{'ADMINPRO_PRODUCTION':'1'},clear=True):
            with self.assertRaises(ImproperlyConfigured): configure({'MIDDLEWARE':[]})
