"""Create the demo accounts used for recordings (idempotent).

Run inside the web container:
    docker compose exec -T web python manage.py shell < tools/recording/seed_user.py

  docs-demo       regular user (NOT staff/superuser) - used for nearly every GIF, so no admin noise
  docs-colleague  second regular user - for sharing / collaboration / teams GIFs
  docs-admin      superuser - only for the "Administrators" page
All use the modern UI (legacy_mode off). Passwords are throwaway: demo instance only.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

User = get_user_model()
PASSWORD = "docs-demo-password"
ACCOUNTS = [
    # username, admin?, extra permissions
    ("docs-demo", False, ["core.can_train", "users.can_invite"]),
    ("docs-colleague", False, ["core.can_train"]),
    ("docs-admin", True, []),
]

for username, admin, perms in ACCOUNTS:
    u, created = User.objects.get_or_create(username=username, defaults={"email": f"{username}@example.org"})
    u.is_staff = u.is_superuser = admin
    u.legacy_mode = False  # documentation is recorded on the modern UI
    u.set_password(PASSWORD)
    u.save()
    u.user_permissions.clear()
    for full in perms:
        app, code = full.split(".")
        u.user_permissions.add(Permission.objects.get(content_type__app_label=app, codename=code))
    print("created" if created else "updated", username, "admin" if admin else "regular", perms)
