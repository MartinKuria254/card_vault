from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Extended Django user with a single role field for RBAC.
    Role enforcement happens in views (decorators) and templates (conditional UI).
    """

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        STAFF = "STAFF", "Staff"
        VIEWER = "VIEWER", "Viewer"

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.VIEWER,
        db_index=True,
    )

    def is_admin_role(self) -> bool:
        return self.role == self.Role.ADMIN

    def is_staff_role(self) -> bool:
        return self.role == self.Role.STAFF

    def is_viewer_role(self) -> bool:
        return self.role == self.Role.VIEWER
