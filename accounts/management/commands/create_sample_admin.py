from django.core.management.base import BaseCommand

from accounts.models import User


class Command(BaseCommand):
    help = "Create sample ADMIN user admin / ChangeMeNow! if it does not exist."

    def handle(self, *args, **options):
        if User.objects.filter(username="admin").exists():
            self.stdout.write(self.style.WARNING('User "admin" already exists.'))
            return
        User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="ChangeMeNow!",
            role=User.Role.ADMIN,
        )
        self.stdout.write(self.style.SUCCESS('Created ADMIN user "admin" — change password in production.'))
