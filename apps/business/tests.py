from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from .models import Department, Project
from .forms import ProjectForm
class BusinessTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user(username='businessmember',password='Test-pass-1234',role='USER')
        self.client.force_login(self.user)
        self.url=reverse('business:list',args=['departments'])
    def grant(self,*codes):
        self.user.user_permissions.add(*Permission.objects.filter(content_type__app_label='business',codename__in=codes))
    def test_denied(self): self.assertEqual(self.client.get(self.url).status_code,403)
    def test_view(self):
        self.grant('view_department'); self.assertEqual(self.client.get(self.url).status_code,200)
    def test_create_denied(self):
        self.grant('view_department'); self.assertEqual(self.client.post(reverse('business:create',args=['departments']),{'name':'IT','code':'IT'}).status_code,403)
    def test_create(self):
        self.grant('view_department','add_department'); self.assertEqual(self.client.post(reverse('business:create',args=['departments']),{'name':'IT','code':'IT','is_active':'on'}).status_code,302); self.assertTrue(Department.objects.filter(code='IT').exists())
    def test_delete_get_safe(self):
        self.grant('view_department','delete_department'); d=Department.objects.create(name='IT',code='IT'); self.client.get(reverse('business:delete',args=['departments',d.pk])); self.assertTrue(Department.objects.filter(pk=d.pk).exists())
    def test_csrf(self):
        self.grant('view_department','add_department'); c=Client(enforce_csrf_checks=True); c.force_login(self.user); self.assertEqual(c.post(reverse('business:create',args=['departments']),{}).status_code,403)
    def test_search(self):
        self.grant('view_department'); Department.objects.create(name='Engineering',code='ENG'); Department.objects.create(name='Finance',code='FIN'); response=self.client.get(self.url,{'q':'ENG'}); self.assertEqual(response.context['page_obj'].paginator.count,1)
    def test_invalid_progress(self): self.assertFalse(ProjectForm(data={'name':'P','start_date':'2026-01-01','status':'active','progress':101}).is_valid())
    def test_invalid_dates(self): self.assertFalse(ProjectForm(data={'name':'P','start_date':'2026-02-01','end_date':'2026-01-01','status':'active','progress':10}).is_valid())
