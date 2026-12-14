from django.test import TestCase, Client
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.urls import reverse
from .models import User

class DynamicRoleTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root=User.objects.create_superuser(username='phase8root',email='p8root@example.com',password='Test-pass-123!')
        cls.member=User.objects.create_user(username='phase8member',email='p8member@example.com',password='Test-pass-123!')
        cls.admin=User.objects.create_user(username='phase8admin',email='p8admin@example.com',password='Test-pass-123!',role='ADMIN')
        call_command('setup_roles')
        cls.group=Group.objects.create(name='CUSTOM:Reader')
        cls.permission=Permission.objects.get(content_type__app_label='accounts',codename='view_workspace_report')
        cls.group.permissions.add(cls.permission)
    def url(self,name,*args): return reverse('accounts:'+name,args=args)
    def test_list(self):
        self.client.force_login(self.root); self.assertContains(self.client.get(self.url('role_list')),'CUSTOM:Reader')
    def test_denied(self):
        for actor in (self.member,self.admin):
            self.client.force_login(actor); self.assertEqual(self.client.get(self.url('role_list')).status_code,403)
    def test_create(self):
        self.client.force_login(self.root); self.assertEqual(self.client.post(self.url('role_create'),{'name':'Analyst','permissions':[self.permission.pk]}).status_code,302); self.assertTrue(Group.objects.filter(name='CUSTOM:Analyst').exists())
    def test_edit(self):
        self.client.force_login(self.root); self.client.post(self.url('role_edit',self.group.pk),{'name':'Renamed'}); self.group.refresh_from_db(); self.assertEqual(self.group.name,'CUSTOM:Renamed'); self.assertFalse(self.group.permissions.exists())
    def test_protected(self):
        self.client.force_login(self.root); pk=Group.objects.get(name='ADMIN').pk; self.assertEqual(self.client.post(self.url('role_delete',pk)).status_code,404); self.assertEqual(self.client.get(self.url('role_edit',pk)).status_code,404)
    def test_forbidden_permission(self):
        self.client.force_login(self.root); p=Permission.objects.get(content_type__app_label='accounts',codename='change_user'); self.client.post(self.url('role_create'),{'name':'Escalate','permissions':[p.pk]}); self.assertFalse(Group.objects.filter(name='CUSTOM:Escalate').exists())
    def test_assign_and_revoke(self):
        self.client.force_login(self.root); self.client.post(self.url('role_assign',self.member.pk),{'roles':[self.group.pk]}); self.client.force_login(self.member); self.assertEqual(self.client.get(self.url('workspace_report')).status_code,200); self.assertEqual(self.client.get(self.url('user_list')).status_code,403); self.client.force_login(self.root); self.client.post(self.url('role_assign',self.member.pk),{}); self.client.force_login(self.member); self.assertEqual(self.client.get(self.url('workspace_report')).status_code,403)
    def test_delete_assigned(self):
        self.member.groups.add(self.group); self.client.force_login(self.root); self.client.post(self.url('role_delete',self.group.pk)); self.assertTrue(Group.objects.filter(pk=self.group.pk).exists()); self.member.groups.remove(self.group); self.client.post(self.url('role_delete',self.group.pk)); self.assertFalse(Group.objects.filter(pk=self.group.pk).exists())
    def test_post_and_csrf(self):
        c=Client(enforce_csrf_checks=True); c.force_login(self.root); self.assertEqual(c.get(self.url('role_delete',self.group.pk)).status_code,405); self.assertEqual(c.post(self.url('role_delete',self.group.pk)).status_code,403)
    def test_setup_preserves_custom(self):
        self.member.groups.add(self.group); call_command('setup_roles'); self.assertTrue(self.member.groups.filter(pk=self.group.pk).exists())
