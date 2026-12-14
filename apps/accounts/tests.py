from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse


User = get_user_model()


class AuthenticationTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.password = "Local-Test-Password-2026!"

        cls.superadmin = User.objects.create_superuser(
            username="test_superadmin",
            email="superadmin@example.com",
            password=cls.password,
        )

        cls.admin = User.objects.create_user(
            username="test_admin",
            email="admin@example.com",
            password=cls.password,
            role=User.Role.ADMIN,
        )

        cls.user = User.objects.create_user(
            username="test_user",
            email="user@example.com",
            password=cls.password,
            role=User.Role.USER,
        )

        call_command("setup_roles")

    def test_login_page_loads(self):

        response = self.client.get(
            reverse("accounts:login")
        )

        self.assertEqual(response.status_code, 200)

    def test_role_based_login_redirects(self):

        cases = [
            (self.superadmin, "dashboard:superadmin"),
            (self.admin, "dashboard:admin"),
            (self.user, "dashboard:user"),
        ]

        for account, destination in cases:

            with self.subTest(role=account.role):

                self.client.logout()

                response = self.client.post(
                    reverse("accounts:login"),
                    {
                        "username": account.username,
                        "password": self.password,
                    },
                    follow=True,
                )

                self.assertEqual(response.status_code, 200)

                self.assertEqual(
                    response.request["PATH_INFO"],
                    reverse(destination),
                )

    def test_invalid_password(self):

        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": self.user.username,
                "password": "incorrect-password",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            response.context["form"].errors
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_inactive_user_cannot_login(self):

        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        result = self.client.login(
            username=self.user.username,
            password=self.password,
        )

        self.assertFalse(result)

    def test_anonymous_dashboard_access(self):

        response = self.client.get(
            reverse("dashboard:superadmin")
        )

        self.assertRedirects(
            response,
            reverse("accounts:login")
            + "?next="
            + reverse("dashboard:superadmin"),
        )

    def test_dashboard_access_matrix(self):

        cases = [
            (self.user, "dashboard:user", 200),
            (self.user, "dashboard:admin", 403),
            (self.user, "dashboard:superadmin", 403),

            (self.admin, "dashboard:user", 403),
            (self.admin, "dashboard:admin", 200),
            (self.admin, "dashboard:superadmin", 403),

            (self.superadmin, "dashboard:user", 200),
            (self.superadmin, "dashboard:admin", 200),
            (self.superadmin, "dashboard:superadmin", 200),
        ]

        for account, url, status in cases:

            with self.subTest(
                role=account.role,
                url=url,
            ):

                self.client.force_login(account)

                response = self.client.get(
                    reverse(url)
                )

                self.assertEqual(
                    response.status_code,
                    status,
                )

    def test_logout(self):

        self.client.force_login(self.user)

        response = self.client.post(
            reverse("accounts:logout")
        )

        self.assertRedirects(
            response,
            reverse("accounts:login"),
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_get_logout_not_allowed(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("accounts:logout")
        )

        self.assertEqual(response.status_code, 405)

    def test_logout_requires_csrf(self):

        client = Client(enforce_csrf_checks=True)

        client.force_login(self.user)

        response = client.post(
            reverse("accounts:logout")
        )

        self.assertEqual(response.status_code, 403)

    def test_admin_has_user_permissions(self):

        self.assertTrue(
            self.admin.has_perm("accounts.add_user")
        )

        self.assertTrue(
            self.admin.has_perm("accounts.change_user")
        )

        self.assertFalse(
            self.admin.has_perm("accounts.delete_user")
        )

    def test_normal_user_has_no_crud_permissions(self):

        for permission in [
            "add_user",
            "change_user",
            "delete_user",
            "view_user",
        ]:

            self.assertFalse(
                self.user.has_perm(
                    f"accounts.{permission}"
                )
            )

    def test_superadmin_has_all_permissions(self):

        self.assertTrue(
            self.superadmin.has_perm(
                "accounts.delete_user"
            )
        )

    def test_django_admin_access(self):

        for account in [self.user, self.admin]:

            self.client.force_login(account)

            response = self.client.get(
                reverse("admin:index")
            )

            self.assertEqual(response.status_code, 302)

        self.client.force_login(self.superadmin)

        response = self.client.get(
            reverse("admin:index")
        )

        self.assertEqual(response.status_code, 200)
