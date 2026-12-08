"""Install the demo font (Junicode) as an eScriptorium Font (idempotent), like an administrator would in the Django admin.

Run inside the web container, with the font copied to /tmp/Junicode-Regular.ttf (setup.sh does both):
    docker compose exec -T web python manage.py shell < tools/recording/seed_font.py
"""
from django.core.files import File

from core.models import Font

if not Font.objects.filter(name="Junicode").exists():
    with open("/tmp/Junicode-Regular.ttf", "rb") as fh:
        font = Font(name="Junicode")
        font.file.save("Junicode-Regular.ttf", File(fh))
        font.save()
print("fonts:", list(Font.objects.values_list("name", flat=True)))
