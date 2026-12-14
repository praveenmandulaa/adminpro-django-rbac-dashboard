from django.test import TestCase, Client
from django.core.management import call_command
from django.urls import reverse
from .models import User

class UserManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root = User.objects.create_superuser("root", "root@example.com", "Test-Pass-2026!")
        cls.admin = User.objects.create_user("manager", "manager@example.com", "Test-Pass-2026!", role=User.Role.ADMIN)
        cls.user = User.objects.create_user("member", "member@example.com", "Test-Pass-2026!")
        call_command("setup_roles")

    def url(self, name, account=None):
        return reverse("accounts:user_" + name, args=[account.pk] if account else [])

    def payload(self, role="USER"):
        return dict(username="newmember", email="new@example.com", role=role, is_active="on", password1="Strong-Unique-2026!", password2="Strong-Unique-2026!")

    def test_user_denied(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.url("list")).status_code, 403)

    def test_anonymous_redirect(self):
        self.assertEqual(self.client.get(self.url("list")).status_code, 302)

    def test_admin_scope(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(self.url("detail", self.root)).status_code, 404)
        self.assertEqual(self.client.get(self.url("update", self.admin)).status_code, 404)
        self.assertEqual(self.client.post(self.url("status", self.root), {"status":"inactive"}).status_code, 404)

    def test_create_and_hash(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(self.url("create"), self.payload()).status_code, 302)
        account = User.objects.get(username="newmember")
        self.assertTrue(account.check_password("Strong-Unique-2026!"))
        self.assertTrue(account.groups.filter(name="USER").exists())
        self.assertFalse(account.is_superuser)

    def test_admin_cannot_escalate(self):
        self.client.force_login(self.admin)
        for role in ("ADMIN", "SUPERADMIN"):
            self.assertEqual(self.client.post(self.url("create"), self.payload(role)).status_code, 200)
        self.assertFalse(User.objects.filter(username="newmember").exists())
        self.client.post(self.url("update", self.user), self.payload("ADMIN"))
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, "USER")

    def test_superadmin_update_role(self):
        self.client.force_login(self.root)
        data = self.payload("ADMIN")
        self.assertEqual(self.client.post(self.url("update", self.user), data).status_code, 302)
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, "ADMIN")
        self.assertEqual(list(self.user.groups.values_list("name", flat=True)), ["ADMIN"])
        self.assertTrue(self.user.check_password("Test-Pass-2026!"))

    def test_status_post_only(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(self.url("status", self.user)).status_code, 405)
        self.assertEqual(self.client.post(self.url("status", self.user), {"status":"inactive"}).status_code, 302)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_delete_policy(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(self.url("delete", self.user)).status_code, 403)
        self.client.force_login(self.root)
        self.assertEqual(self.client.get(self.url("delete", self.user)).status_code, 405)
        self.assertEqual(self.client.post(self.url("delete", self.root)).status_code, 404)
        self.assertEqual(self.client.post(self.url("delete", self.user)).status_code, 302)
        self.assertFalse(User.objects.filter(pk=self.user.pk).exists())

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.root)
        self.assertEqual(client.post(self.url("delete", self.user)).status_code, 403)

    def test_search(self):
        self.client.force_login(self.root)
        response = self.client.get(self.url("list"), {"q":"member", "role":"USER", "status":"active"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["page_obj"]), [self.user])
