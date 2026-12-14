from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .profile_models import LoginEvent, ProfilePreference

class ProfileTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user=get_user_model().objects.create_user(username='profile_member',email='profile@example.com',password='Strong-test-pass-987!')
    def setUp(self):
        self.client.force_login(self.user)
        self.url=reverse('accounts:profile')
    def test_profile_page(self):
        self.assertEqual(self.client.get(self.url).status_code,200)
    def test_anonymous(self):
        self.client.logout(); self.assertEqual(self.client.get(self.url).status_code,302)
    def test_details_no_escalation(self):
        r=self.client.post(self.url,{'action':'details','first_name':'New','last_name':'Name','email':'new@example.com','phone_number':'','role':'SUPERADMIN','is_superuser':'True'})
        self.assertEqual(r.status_code,302); self.user.refresh_from_db(); self.assertEqual(self.user.first_name,'New'); self.assertFalse(self.user.is_superuser); self.assertEqual(self.user.role,'USER')
    def test_preferences(self):
        self.assertEqual(self.client.post(self.url,{'action':'preferences','theme':'dark'}).status_code,302); self.assertEqual(ProfilePreference.objects.get(user=self.user).theme,'dark')
    def test_password(self):
        r=self.client.post(self.url,{'action':'password','old_password':'Strong-test-pass-987!','new_password1':'Different-strong-pass-345!','new_password2':'Different-strong-pass-345!'})
        self.assertEqual(r.status_code,302); self.user.refresh_from_db(); self.assertTrue(self.user.check_password('Different-strong-pass-345!')); self.assertEqual(self.client.get(self.url).status_code,200)
    def test_login_history(self):
        self.assertTrue(LoginEvent.objects.filter(user=self.user).exists())
    def test_remove_post_only(self):
        self.assertEqual(self.client.get(reverse('accounts:profile_remove_picture')).status_code,405)
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True); c.force_login(self.user); self.assertEqual(c.post(self.url,{'action':'preferences','theme':'dark'}).status_code,403)
