"""Create the demo user used for recordings (idempotent, additive only).

Run inside the web container:
    docker compose exec -T web python manage.py shell < tools/recording/seed_user.py
"""
from django.contrib.auth import get_user_model

User = get_user_model()
u, created = User.objects.get_or_create(
    username="docs-demo", defaults={"email": "docs-demo@example.org", "is_staff": True, "is_superuser": True}
)
u.legacy_mode = False  # documentation is recorded on the modern UI
u.set_password("docs-demo-password")  # throwaway demo instance only
u.save()
print("created" if created else "updated", u.username)
