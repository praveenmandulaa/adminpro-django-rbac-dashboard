from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.auth import get_user_model
from django.db import transaction


User = get_user_model()


class Command(BaseCommand):

    help = "Initialize application roles and permissions"

    @transaction.atomic
    def handle(self, *args, **options):

        role_permissions = {
            "USER": [],
            "ADMIN": [
                "view_user",
                "add_user",
                "change_user",
            ],
            "SUPERADMIN": [],
        }

        for role, codenames in role_permissions.items():

            group, created = Group.objects.get_or_create(
                name=role
            )

            permissions = Permission.objects.filter(
                content_type__app_label="accounts",
                content_type__model="user",
                codename__in=codenames,
            )

            group.permissions.set(permissions)

            status = "Created" if created else "Updated"

            self.stdout.write(
                self.style.SUCCESS(
                    f"{status} group: {role}"
                )
            )

        managed_groups = Group.objects.filter(
            name__in=role_permissions.keys()
        )

        for user in User.objects.all():

            if user.role not in role_permissions:
                continue

            if user.is_superuser != (
                user.role == User.Role.SUPERADMIN
            ):
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipped inconsistent account: "
                        f"{user.username}"
                    )
                )
                continue

            group = Group.objects.get(name=user.role)

            user.groups.remove(*managed_groups)
            user.groups.add(group)

            self.stdout.write(
                f"Assigned {user.username} to {group.name}"
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Role and permission setup completed."
            )
        )
