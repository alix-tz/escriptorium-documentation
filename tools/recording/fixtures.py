"""Editor fixture: a throw-away document ("Editor demo") whose single page is a copy of Demo poem's page 3
(regions, lines, transcription). Editor scenarios change it freely; `reset_editor_doc` puts it back
(off-camera) before every run, so each GIF starts from the same state."""
import io
import os

from .seed import PROJECT, api, login, results

EDITOR_DOC = "Editor demo"
SOURCE_DOC, SOURCE_PART = "Demo poem", 3
LAYER = "pp-ocr medium"
TYPOS = {"gold cord": "gokd cord"}      # recognition mistakes planted in the copy, for the "fix transcription" GIFs


def _session(cfg):
    base = cfg["base_url"].rstrip("/")
    return base, login(base, os.environ.get("ESCRIPTORIUM_USER", cfg["username"]),
                       os.environ.get("ESCRIPTORIUM_PASSWORD", cfg["password"]))


def reset_editor_doc(cfg, drop_regions=None, skew_line=None, drop_lines=(), manual_text=False, annotations=False):
    """Return (document pk, part pk) of a freshly restored editor fixture.
    annotations: create the "Fingerprints" (image, rectangle) and "Names" (text, background colour) categories.
    manual_text: also fill the "manual" layer with the correct text (for the comparison GIF).
    skew_line: order of a line whose baseline end point is moved down by 40 px (for the "fix baseline" GIF).
    drop_regions: None (keep all), "fig" (remove the figure caption region) or "all" (no regions, lines kept)."""
    base, s = _session(cfg)
    docs = results(api(s, base, "get", "documents/?page_size=100"))
    src = next(d for d in docs if d["name"] == SOURCE_DOC)["pk"]
    proj = next(p for p in results(api(s, base, "get", "projects/?page_size=100")) if p["name"] == PROJECT)
    for old in [d for d in docs if d["name"] == EDITOR_DOC]:      # recreate: removes custom ontology types too
        api(s, base, "delete", f"documents/{old['pk']}/")
    doc = api(s, base, "post", "documents/", json={
        "name": EDITOR_DOC, "project": proj["slug"], "main_script": "Latin", "read_direction": "ltr"})
    d = doc["pk"]

    # source page
    sp = api(s, base, "get", f"documents/{src}/parts/{SOURCE_PART}/")
    blocks = results(api(s, base, "get", f"documents/{src}/parts/{SOURCE_PART}/blocks/?page_size=500"))
    lines = results(api(s, base, "get", f"documents/{src}/parts/{SOURCE_PART}/lines/?page_size=500"))
    trs = results(api(s, base, "get", f"documents/{src}/parts/{SOURCE_PART}/transcriptions/?page_size=2000"))
    src_layers = {t["pk"]: t["name"] for t in results(api(s, base, "get", f"documents/{src}/transcriptions/"))}

    # (re)create the single page
    for p in results(api(s, base, "get", f"documents/{d}/parts/?page_size=100")):
        api(s, base, "delete", f"documents/{d}/parts/{p['pk']}/")
    img = s.get(base + sp["image"]["uri"]).content
    part = api(s, base, "post", f"documents/{d}/parts/",
               files={"image": (sp["filename"], io.BytesIO(img), "image/jpeg")}, data={"name": "Page 1", "typology": ""})
    pp = part["pk"]

    # layers of the editor doc
    layers = {t["name"]: t["pk"] for t in results(api(s, base, "get", f"documents/{d}/transcriptions/"))}
    for name in set(src_layers.values()) | {LAYER}:
        if name not in layers:
            layers[name] = api(s, base, "post", f"documents/{d}/transcriptions/", json={"name": name})["pk"]

    bmap = {}
    for b in sorted(blocks, key=lambda x: x["order"]):
        if drop_regions == "all" or (drop_regions == "fig" and b["box"][0] == [715, 924]):
            continue
        nb = api(s, base, "post", f"documents/{d}/parts/{pp}/blocks/",
                 json={"document_part": pp, "box": b["box"], "typology": b["typology"]})
        bmap[b["pk"]] = nb["pk"]
    lmap = {}
    for l in sorted(lines, key=lambda x: x["order"]):
        if l["order"] in drop_lines:
            continue
        baseline = [list(pt) for pt in l["baseline"]]
        if skew_line is not None and l["order"] == skew_line:
            baseline[-1][1] += 40
        nl = api(s, base, "post", f"documents/{d}/parts/{pp}/lines/", json={
            "document_part": pp, "baseline": baseline, "mask": l["mask"],
            "region": bmap.get(l["region"]), "typology": l.get("typology")})
        lmap[l["pk"]] = nl["pk"]
    for t in trs:
        if t["line"] in lmap:
            api(s, base, "post", f"documents/{d}/parts/{pp}/transcriptions/", json={
                "line": lmap[t["line"]], "transcription": layers[src_layers[t["transcription"]]],
                "content": _typo(t["content"]), "graphs": None if _typo(t["content"]) != t["content"] else t.get("graphs")})
    if manual_text:
        manual = layers["manual"]
        for t in trs:
            if t["line"] in lmap:
                api(s, base, "post", f"documents/{d}/parts/{pp}/transcriptions/", json={
                    "line": lmap[t["line"]], "transcription": manual, "content": t["content"]})
    if annotations:
        cats = {}
        for body in ({"name": "Fingerprints", "abbreviation": "Fgp", "marker_type": "Rectangle", "marker_detail": "#E63946",
                      "has_comments": True, "typology": {"name": "Image"}},
                     {"name": "Stamps", "abbreviation": "Stp", "marker_type": "Polygon", "marker_detail": "#2A9D8F",
                      "has_comments": False, "typology": {"name": "Image"}},
                     {"name": "Names", "abbreviation": "Nam", "marker_type": "Background Color", "marker_detail": "#FFD166",
                      "has_comments": False, "typology": {"name": "Text"}}):
            cats[body["name"]] = api(s, base, "post", f"documents/{d}/taxonomies/annotations/", json=body)["pk"]
        if annotations == "annotated":
            api(s, base, "post", f"documents/{d}/parts/{pp}/annotations/image/", json={
                "part": pp, "taxonomy": cats["Fingerprints"], "components": [], "comments": [],
                "coordinates": [[700, 905], [1000, 905], [1000, 1000], [700, 1000]]})
            first = sorted((l for l in lines if l["order"] not in drop_lines), key=lambda x: x["order"])[2]
            api(s, base, "post", f"documents/{d}/parts/{pp}/annotations/text/", json={
                "part": pp, "taxonomy": cats["Names"], "components": [], "comments": [], "transcription": layers[LAYER],
                "start_line": lmap[first["pk"]], "start_offset": 4, "end_line": lmap[first["pk"]], "end_offset": 9})
    return d, pp


def _typo(text):
    for good, bad in TYPOS.items():
        text = text.replace(good, bad)
    return text


TAGS_PROJECT = "Tags demo"
TAG_DOCS = ["Letters 1850", "Poems", "Receipts", "Parish register"]


def reset_tags_project(cfg, with_tags=False):
    """Recreate a project of four empty documents; with_tags: add tags "French"/"To review"/"Gold" and assign some."""
    base, s = _session(cfg)
    for p in results(api(s, base, "get", "projects/?page_size=100")):
        if p["name"] == TAGS_PROJECT:
            api(s, base, "delete", f"projects/{p['id']}/")
    proj = api(s, base, "post", "projects/", json={"name": TAGS_PROJECT})
    docs = [api(s, base, "post", "documents/", json={"name": n, "project": proj["slug"], "main_script": "Latin",
                                                     "read_direction": "ltr"}) for n in TAG_DOCS]
    if with_tags:
        tags = {}
        for name, color in (("French", "#E63946"), ("To review", "#FFD166"), ("Gold", "#2A9D8F")):
            tags[name] = api(s, base, "post", f"projects/{proj['id']}/tags/", json={"name": name, "color": color})["pk"]
        for d, names in zip(docs, (("French", "To review"), ("Gold",), ("French",), ())):
            if names:
                api(s, base, "patch", f"documents/{d['pk']}/", json={"tags": [tags[n] for n in names]})
    return proj["slug"], [d["pk"] for d in docs]


TRAIN_MODELS = ("Fashion recognizer", "Fashion segmenter")


def reset_training(cfg):
    """Off-camera: remove saved collections and the models created by the training scenarios."""
    base, s = _session(cfg)
    for c in results(api(s, base, "get", "collections/?page_size=100")):
        api(s, base, "delete", f"collections/{c['id']}/")
    for m in results(api(s, base, "get", "models/?page_size=100")):
        if m["name"] in TRAIN_MODELS:
            api(s, base, "delete", f"models/{m['pk']}/")
