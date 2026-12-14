from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from rest_framework.test import APITestCase
from apps.business.models import Department
class ApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        U=get_user_model(); cls.member=U.objects.create_user(username='api_member',email='api_member@example.com',password='Strong-api-987!'); cls.root=U.objects.create_superuser(username='api_root',email='api_root@example.com',password='Strong-api-987!'); call_command('setup_roles')
        cls.department=Department.objects.create(name='Engineering',code='ENG')
    def auth(self,user): self.client.force_authenticate(user)
    def test_anonymous(self): self.assertEqual(self.client.get('/api/v1/profile/').status_code,401)
    def test_login_refresh_logout(self):
        r=self.client.post('/api/v1/auth/login/',{'username':'api_member','password':'Strong-api-987!'}); self.assertEqual(r.status_code,200,r.data)
        r=self.client.post('/api/v1/auth/refresh/',{'refresh':r.data['refresh']}); self.assertEqual(r.status_code,200,r.data)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+r.data['access']); self.assertEqual(self.client.get('/api/v1/profile/').status_code,200)
        token=r.data['refresh']; self.assertEqual(self.client.post('/api/v1/auth/logout/',{'refresh':token}).status_code,204); self.assertEqual(self.client.post('/api/v1/auth/refresh/',{'refresh':token}).status_code,401)
    def test_profile_no_escalation(self):
        self.auth(self.member); self.assertEqual(self.client.patch('/api/v1/profile/',{'role':'SUPERADMIN','first_name':'Test'}).status_code,200); self.member.refresh_from_db(); self.assertEqual(self.member.role,'USER')
    def test_users_denied(self): self.auth(self.member); self.assertEqual(self.client.get('/api/v1/users/').status_code,403)
    def test_business_denied(self): self.auth(self.member); self.assertEqual(self.client.get('/api/v1/departments/').status_code,403)
    def test_delegated_read(self):
        self.member.user_permissions.add(Permission.objects.get(content_type__app_label='business',codename='view_department')); self.auth(self.member); self.assertEqual(self.client.get('/api/v1/departments/').status_code,200); self.assertEqual(self.client.post('/api/v1/departments/',{'name':'HR','code':'HR'}).status_code,403)
    def test_department_create(self): self.auth(self.root); self.assertEqual(self.client.post('/api/v1/departments/',{'name':'HR','code':'HR'}).status_code,201)
    def test_project_dates(self): self.auth(self.root); self.assertEqual(self.client.post('/api/v1/projects/',{'name':'Bad','start_date':'2026-12-14','end_date':'2026-12-01'}).status_code,400)
    def test_search(self): self.auth(self.root); r=self.client.get('/api/v1/departments/?search=Engineering'); self.assertEqual(r.data['count'],1)
    def test_schema(self): self.assertEqual(self.client.get('/api/v1/schema/').status_code,200)
