"""
🖼 Atlas Thumbnail Iterator + 💾 Atlas Save Thumbnail - generate the hover previews of every Atlas list.

Iterator: walks through one sheet of an Atlas library (styles, hyperstyles, poses, outfits, locations…),
builds a neutral test prompt for the current row and gives the file name to use.
Save: resizes (Lanczos), sharpens lightly and saves a small JPEG or PNG into thumbnails/.
Files can be named after the ID (HS0042.jpg) or after the row name (Hair Flip.jpg); both show on hover.
"""
import os
import re

try:
    from .atlas_core import (THUMB_DIR, THUMB_EXT, clean, hier_label, load_workbook_dict, safe_name, find_library)
except ImportError:
    from atlas_core import (THUMB_DIR, THUMB_EXT, clean, hier_label, load_workbook_dict, safe_name, find_library)

# "Library | Sheet": (xlsx, sheet, name columns (label, last = name), text column(s), category column)
SHEETS = {
    "Style | Styles": ("style_atlas_library.xlsx", "Styles", ("Style Name",), ("Long Version", "Short Version"), "Category"),
    "Style | Hyperstyles": ("style_atlas_library.xlsx", "Hyperstyles", ("Style Name",), ("Hyper_Prompt",), "Category"),
    "Style | Lighting": ("style_atlas_library.xlsx", "Lighting", ("Umbrella", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Style | Moods": ("style_atlas_library.xlsx", "Moods", ("Umbrella", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Style | Presets": ("style_atlas_library.xlsx", "Presets", ("Name",), ("Long_Prompt", "Short_Prompt"), ""),
    "Character | Known_Characters": ("character_atlas_library.xlsx", "Known_Characters", ("Franchise", "Character", "Variant"), ("Long_Prompt", "Short_Prompt"), "Medium_Tag"),
    "Character | Outfits": ("character_atlas_library.xlsx", "Outfits", ("Category", "Name"), ("Long_Prompt", "Short_Prompt"), "Category"),
    "Character | Outfit_Presets": ("character_atlas_library.xlsx", "Outfit_Presets", ("Category", "Name"), ("Name",), "Category"),
    "Character | Poses": ("character_atlas_library.xlsx", "Poses", ("Category", "Subcategory", "Pose"), ("Long_Prompt", "Short_Prompt"), "Category"),
    "Character | Hand_Poses": ("character_atlas_library.xlsx", "Hand_Poses", ("Category", "Name"), ("Long_Prompt", "Short_Prompt"), "Category"),
    "Character | Expressions": ("character_atlas_library.xlsx", "Expressions", ("Umbrella", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Character | Makeup": ("character_atlas_library.xlsx", "Makeup", ("Umbrella", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Character | Accessories": ("character_atlas_library.xlsx", "Accessories", ("Category", "Name"), ("Long_Prompt", "Short_Prompt"), "Category"),
    "Character | Archetypes": ("character_atlas_library.xlsx", "Archetypes", ("Umbrella", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Setting | Locations": ("setting_atlas_library.xlsx", "Locations", ("Category", "Umbrella", "Item", "Variant"), ("Long_Prompt", "Short_Prompt"), "Category"),
    "Setting | Simple_Backgrounds": ("setting_atlas_library.xlsx", "Simple_Backgrounds", ("Umbrella", "Item", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Setting | Studios": ("setting_atlas_library.xlsx", "Studios", ("Umbrella", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Setting | Known_Locations": ("setting_atlas_library.xlsx", "Known_Locations", ("Franchise", "Location", "Variant"), ("Long_Prompt", "Short_Prompt"), "Franchise"),
    "Setting | Time_Of_Day": ("setting_atlas_library.xlsx", "Time_Of_Day", ("Umbrella", "Variant"), ("Long_Prompt", "Short_Prompt"), "Umbrella"),
    "Presets | Workflow_Presets": ("atlas_presets_library.xlsx", "Workflow_Presets", ("Group", "Name"), ("Subject_Long", "Subject_Short"), "Group"),
}
NAMING = ["By ID (HS0042.jpg)", "By name (Hair Flip.jpg)"]
LINE_ART = ("pixel", "ink", "manga", "comic", "line", "drawing", "vector", "engraving", "etching", "graphic", "poster",
            "tattoo", "woodcut", "linocut", "lineart", "sketch", "blueprint")
DEFAULT_TEMPLATE = "{item}\n\nA woman sitting on a wooden chair."


def _templates():
    data, _ = load_workbook_dict("atlas_presets_library.xlsx")
    return {r.get("Key"): r.get("Template", "") for r in data.get("Thumbnail_Templates", []) if r.get("Key")}


def _rows(source, flt):
    xlsx, sheet, name_cols, text_cols, cat_col = SHEETS[source]
    data, err = load_workbook_dict(xlsx)
    rows = []
    for r in data.get(sheet, []):
        if not r.get("ID") or r.get("Level", "Variant") in ("Umbrella", "Item"):
            continue
        label = hier_label(r, *name_cols)
        if not label:
            continue
        hay = " ".join(str(v) for v in r.values()).lower()
        if flt and not all(w in hay for w in flt.lower().split()):
            continue
        text = next((r.get(c) for c in text_cols if r.get(c)), "")
        rows.append(dict(id=r["ID"], label=label, name=safe_name(label), text=text, cat=r.get(cat_col, "") if cat_col else ""))
    return rows, err


def _has_thumb(stem):
    return any(os.path.isfile(os.path.join(THUMB_DIR, stem + e)) for e in THUMB_EXT)


class AtlasThumbnailIterator:
    DESCRIPTION = """🖼 Atlas Thumbnail Iterator builds one thumbnail prompt per run.

• source: which list to illustrate (Style | Hyperstyles, Character | Poses, Setting | Locations…).
• filter: words that must appear in the row (e.g. 'Photography', 'Sport'). Empty = whole sheet.
• only_missing: skips rows that already have a thumbnail, so you can stop and resume any time.
• index: set it to 'increment' and turn on Auto Queue (or queue N runs) to walk through the list.
• naming: files named after the ID or after the row name. Both show on hover in the Atlas dropdowns.
• template: {item} is replaced by the row text. Empty = the template from atlas_presets_library.xlsx.
Wire prompt → your text encoder, filename and category → 💾 Atlas Save Thumbnail."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "source": (list(SHEETS.keys()),),
            "filter": ("STRING", {"default": "", "tooltip": "Words that must appear in the row. Empty = all rows."}),
            "only_missing": ("BOOLEAN", {"default": True}),
            "index": ("INT", {"default": 0, "min": 0, "max": 999999, "control_after_generate": True}),
            "naming": (NAMING,),
            "template": ("STRING", {"multiline": True, "default": "", "tooltip": "{item} = the row text. Empty = library template."}),
        }}

    RETURN_TYPES = ("STRING", "STRING", "STRING", "INT", "STRING")
    RETURN_NAMES = ("prompt", "filename", "category", "remaining", "info")
    FUNCTION = "next"
    CATEGORY = "Style Atlas/Thumbnails"

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")      # re-evaluate every run (the list of missing thumbnails changes)

    def next(self, source, filter="", only_missing=True, index=0, naming=NAMING[0], template=""):
        rows, err = _rows(source, filter.strip())
        if err:
            return ("", "", "", 0, f"⚠ {err}")
        by_name = naming == NAMING[1]
        counts = {}
        for r in rows:
            counts[r["name"].lower()] = counts.get(r["name"].lower(), 0) + 1
        for r in rows:   # same name twice in a sheet -> add the ID so nothing is overwritten
            r["stem"] = (r["name"] if counts[r["name"].lower()] == 1 else f"{r['name']} {r['id']}") if by_name else r["id"]
        todo = [r for r in rows if not (only_missing and (_has_thumb(r["stem"]) or _has_thumb(r["id"])))]
        if not todo:
            return ("", "", "", 0, f"✓ {source}: every thumbnail exists ({len(rows)} rows)")
        r = todo[0] if only_missing else todo[index % len(todo)]
        tpl = template.strip() or _templates().get(source) or DEFAULT_TEMPLATE
        prompt = tpl.replace("{item}", r["text"].strip()) if "{item}" in tpl else f"{tpl} {r['text']}"
        info = f"{source} · {r['label']} [{r['id']}] → {r['stem']} · {len(todo)} left"
        return (prompt.strip(), r["stem"], r["cat"], len(todo), info)


class AtlasSaveThumbnail:
    DESCRIPTION = """💾 Atlas Save Thumbnail saves small, well-compressed previews into thumbnails/.

• size: longest side in pixels (256 is a good default, 320 for sharper previews).
• format: JPEG (small) or PNG (lossless). quality applies to JPEG (90 by default).
• chroma: Auto keeps full color detail (4:4:4) for line art, pixel art, ink, manga and vector styles, 4:2:0 otherwise.
• Images are resized with Lanczos, lightly sharpened and saved without metadata (no workflow embedded).
• An empty filename (nothing left to do) saves nothing."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "images": ("IMAGE",),
            "filename": ("STRING", {"default": "", "forceInput": True}),
            "size": ("INT", {"default": 256, "min": 64, "max": 2048, "step": 16}),
            "format": (["JPEG", "PNG"],),
            "quality": ("INT", {"default": 90, "min": 50, "max": 100}),
            "chroma": (["Auto", "4:2:0", "4:4:4"],),
            "sharpen": ("BOOLEAN", {"default": True}),
            "overwrite": ("BOOLEAN", {"default": True}),
        }, "optional": {
            "category": ("STRING", {"default": "", "forceInput": True}),
            "folder": ("STRING", {"default": "", "tooltip": "Empty = the Atlas thumbnails/ folder."}),
        }}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("saved_path",)
    FUNCTION = "save"
    OUTPUT_NODE = True
    CATEGORY = "Style Atlas/Thumbnails"

    def save(self, images, filename="", size=256, format="JPEG", quality=90, chroma="Auto", sharpen=True,
             overwrite=True, category="", folder=""):
        from PIL import Image, ImageFilter
        import numpy as np
        stem = safe_name(filename or "")
        if not stem:
            return {"ui": {"text": ["nothing to save"]}, "result": ("",)}
        out_dir = folder.strip() or THUMB_DIR
        os.makedirs(out_dir, exist_ok=True)
        ext = ".jpg" if format == "JPEG" else ".png"
        path = os.path.join(out_dir, stem + ext)
        if os.path.exists(path) and not overwrite:
            return {"ui": {"text": [f"exists: {path}"]}, "result": (path,)}
        arr = images[0].cpu().numpy() if hasattr(images[0], "cpu") else images[0]
        img = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype("uint8")).convert("RGB")
        img.thumbnail((size, size), Image.LANCZOS)
        if sharpen:
            img = img.filter(ImageFilter.UnsharpMask(radius=0.6, percent=60, threshold=2))
        clean_img = Image.new("RGB", img.size)          # drop every metadata chunk
        clean_img.putdata(list(img.getdata()))
        if format == "JPEG":
            line = any(w in (category or "").lower() for w in LINE_ART)
            sub = {"4:2:0": 2, "4:4:4": 0}.get(chroma, 0 if line else 2)
            clean_img.save(path, "JPEG", quality=int(quality), optimize=True, progressive=True, subsampling=sub)
        else:
            clean_img.save(path, "PNG", optimize=True)
        for other in (".jpg", ".jpeg", ".png", ".webp"):   # avoid two thumbnails for the same row
            p2 = os.path.join(out_dir, stem + other)
            if other != ext and os.path.isfile(p2) and overwrite:
                try:
                    os.remove(p2)
                except OSError:
                    pass
        kb = os.path.getsize(path) / 1024
        return {"ui": {"text": [f"saved {os.path.basename(path)} ({kb:.0f} KB)"]}, "result": (path,)}


NODE_CLASS_MAPPINGS = {"AtlasThumbnailIterator": AtlasThumbnailIterator, "AtlasSaveThumbnail": AtlasSaveThumbnail}
NODE_DISPLAY_NAME_MAPPINGS = {"AtlasThumbnailIterator": "🖼 Atlas Thumbnail Iterator",
                              "AtlasSaveThumbnail": "💾 Atlas Save Thumbnail"}
