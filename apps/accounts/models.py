from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import CustomUserManager


class User(AbstractUser):

    class Role(models.TextChoices):
        USER = "USER", "User"
        ADMIN = "ADMIN", "Admin"
        SUPERADMIN = "SUPERADMIN", "Super Admin"

    email = models.EmailField(
        unique=True
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER,
        db_index=True
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True
    )

    profile_image = models.ImageField(
        upload_to="profiles/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    objects = CustomUserManager()

    REQUIRED_FIELDS = ["email"]

    class Meta:
        db_table = "users"
        permissions = [("view_workspace_report", "Can view workspace report")]
        ordering = ["-created_at"]

    def __str__(self):
        return self.username

    @property
    def full_name(self):
        return self.get_full_name() or self.username

    @property
    def is_normal_user(self):
        return (
            self.role == self.Role.USER
            and not self.is_superuser
        )

    @property
    def is_admin(self):
        return (
            self.role == self.Role.ADMIN
            and not self.is_superuser
        )

    @property
    def is_super_admin(self):
        return (
            self.role == self.Role.SUPERADMIN
            and self.is_superuser
        )

from .profile_models import ProfilePreference, LoginEvent
from . import profile_signals
