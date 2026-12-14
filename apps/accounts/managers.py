from django.contrib.auth.models import UserManager


class CustomUserManager(UserManager):

    def create_user(
        self, username, email=None, password=None, **extra_fields
    ):
        extra_fields.setdefault("role", "USER")
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)

        if (
            extra_fields["role"] == "SUPERADMIN"
            or extra_fields["is_superuser"]
        ):
            raise ValueError(
                "Use create_superuser() to create a super admin."
            )

        return super().create_user(
            username, email, password, **extra_fields
        )

    def create_superuser(
        self, username, email=None, password=None, **extra_fields
    ):
        extra_fields.setdefault("role", "SUPERADMIN")
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields["role"] != "SUPERADMIN":
            raise ValueError(
                "Superuser must have the SUPERADMIN role."
            )

        return super().create_superuser(
            username, email, password, **extra_fields
        )
