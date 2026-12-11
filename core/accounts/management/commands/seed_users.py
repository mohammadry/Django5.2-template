import random

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = "Create fake users with profiles for local development (needs Faker)."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=10)
        parser.add_argument("--password", default="password123")

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_users only runs when DEBUG=True.")
        try:
            from faker import Faker
        except ImportError:
            raise CommandError(
                "Faker is not installed. Run: pip install -r requirements/dev.txt"
            )

        fake = Faker()
        created = 0
        for _ in range(options["count"]):
            email = fake.unique.email().lower()
            if User.objects.filter(email=email).exists():
                continue
            user = User.objects.create_user(
                email=email,
                password=options["password"],
                is_active=True,
                is_verified=True,
            )
            profile = user.user_profile
            profile.first_name = fake.first_name()
            profile.last_name = fake.last_name()
            profile.phone_number = "09" + "".join(
                str(random.randint(0, 9)) for _ in range(9)
            )
            profile.description = fake.sentence(nb_words=12)
            profile.save()
            created += 1
        self.stdout.write(self.style.SUCCESS(f"Created {created} users."))
