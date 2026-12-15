"""Files the import scenarios upload, derived from docs/files/demo_images.zip (cached, git-ignored)."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CACHE = Path(__file__).parent / ".cache"
ZIP = ROOT / "docs" / "files" / "demo_images.zip"


def demo_images(n=3):
    """Extract the first n demo JPGs; return their paths."""
    out = CACHE / "images"
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP) as z:
        names = sorted(x for x in z.namelist() if x.lower().endswith(".jpg"))[:n]
        for name in names:
            if not (out / name).exists():
                (out / name).write_bytes(z.read(name))
    return [str(out / n_) for n_ in names]


def demo_pdf(n=3):
    """A small PDF built from the demo images."""
    from PIL import Image
    pdf = CACHE / "demo_pages.pdf"
    if not pdf.exists():
        imgs = [Image.open(p).convert("RGB") for p in demo_images(n)]
        imgs[0].save(pdf, save_all=True, append_images=imgs[1:], resolution=100)
    return str(pdf)


def export_zip():
    """PageXML export (with images + METS.xml) saved by the export_download scenario."""
    return str(CACHE / "exports" / "pagexml_with_images.zip")
