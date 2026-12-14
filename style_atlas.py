"""
🎨 Style Atlas - decides HOW the image looks: a rendering style, a ✦ hyperstyle, 🖌 artists (or a ★ preset) plus optional
modifiers (quality, genre, palette, composition x3), lighting and mood, from style_atlas_library.xlsx.

The node works on its own (Python only). js/style_atlas.js adds the linked filters, live counts and
collapsible sections; js/atlas_common.js adds the ❔ help; if any JS fails, the node still runs.
"""
import re
import random

try:
    from .atlas_core import (strip_tokens, NONE, BYPASS, RANDOM, RANDOM_ALL, SEP, Options, clean, hier_label, pick,
                             load_workbook_dict, library_mtime, register_thumbs, expand_wildcards,
                             wildcard_signature, seed_input, section, memo_library, PRESET_TYPE, apply_preset, parse_spec,
                             style_negative, merge_negative, NEGATIVE_MODES)
except ImportError:  # standalone tests
    from atlas_core import (strip_tokens, NONE, BYPASS, RANDOM, RANDOM_ALL, SEP, Options, clean, hier_label, pick,
                            load_workbook_dict, library_mtime, register_thumbs, expand_wildcards,
                            wildcard_signature, seed_input, section, memo_library, PRESET_TYPE, apply_preset, parse_spec,
                            style_negative, merge_negative, NEGATIVE_MODES)

LIBRARY = "style_atlas_library.xlsx"
NODE = "StyleAtlasNode"
ALL = "All"
STAR = "★ "
MODE_STYLE, MODE_HYPER, MODE_PRESET, MODE_MODS = "Style", "✦ Hyperstyle", "★ Preset", "Modifiers only"
MODE_ARTIST = "🖌 Artist"
MODES = [BYPASS, MODE_STYLE, MODE_HYPER, MODE_ARTIST, MODE_PRESET, MODE_MODS, RANDOM_ALL]
ARTIST_SLOTS = 3
MODIFIER_CATEGORIES = ["Quality", "Genre", "Palette", "Composition"]
COMPOSITION_SLOTS = 3
VERSIONS = ["Short (fallback Long)", "Long (fallback Short)", "Short only", "Long only"]
REALISM = [ALL, "1", "2", "3", "4", "5"]
REALISM_MODE = ["Exact", "±1"]
SUBJECT_PREFIX = "subject: "
DEFAULT_SUBJECTS = ("Main",)
DEFAULT_POSITIONS = {
    "Prompt, style": "{prompt}, {style}",
    "Style, prompt": "{style}, {prompt}",
    "Style: style. Subject: prompt": "Style: {style} Subject: {prompt}",
    "Subject: prompt. Style: style": "Subject: {prompt}. Style: {style}",
    "Prompt. Style": "{prompt}. {style}",
    "Prompt, in the style of style": "{prompt}, in the style of {style}",
    "Prompt, rendered as style": "{prompt}, rendered as {style}",
    "Prompt + new line + style": "{prompt}\n{style}",
    "Style only": "{style}",
    "Custom template": None,
}

HELP = """🎨 Style Atlas decides how the image looks.

• mode: None (bypass) does nothing, Style picks a style, ✦ Hyperstyle picks a very long, richly detailed style (Hyperstyles sheet), 🖌 Artist blends 1 to 3 artists, ★ Preset picks a ready-made combo, Modifiers only keeps just the quality / genre / palette / composition / lighting / mood layers, 🎲 Random (all sources) rolls a style, a hyperstyle or a preset.
• version: Short is lighter, Long is richer. Long suits Krea 2 well. Hyperstyles always use their own long text.
• Hyperstyles never describe the subject, except Category = Character Design (tick "Portrait & Character").
• FILTERS: tick one or more subjects (Main, Portrait & Character…), then narrow by era, realism, category. The counts show what is left. drawn_as (Auto / Female / Male) works on Portrait & Character styles and on character design hyperstyles.
• 🖌 Artist: artists are also in Style mode (Subcategory = Artist); Artist mode blends up to three of them.
• MODIFIERS / LOOK: optional layers on top of the style. "Group | 🎲 Random" rolls inside a group.
• ADVANCED: where the style goes in the prompt and whether style names are kept.
• Wildcards: __adjective__ in the prompt becomes a random line of wildcards/adjective.txt.
• negative (ADVANCED): Auto writes a negative prompt that suits the chosen style (useful for SDXL / Pony / Illustrious; Krea and Flux mostly ignore it). A 'Negative' cell in the library always wins.
• atlas_preset (optional input): wire it from 🧭 Atlas Preset to apply a ready-made look; unwire it to get your own settings back.
• Type in an open dropdown to search it.
• seed: same seed, same result. info shows every choice with its ID."""


# --------------------------------------------------------------------------- library
def library():
    return memo_library(LIBRARY, _build_library)


def _build_library():
    data, err = load_workbook_dict(LIBRARY)
    styles, mods = [], {c: [] for c in MODIFIER_CATEGORIES}
    for r in data.get("Styles", []):
        name = r.get("Style Name")
        short, long_ = r.get("Short Version", ""), r.get("Long Version", "")
        if not name or not (short or long_):
            continue
        try:
            real = int(float(r.get("Realism (1-5)") or r.get("Realism") or 3))
        except ValueError:
            real = 3
        d = dict(id=r.get("ID", ""), name=name, cat=r.get("Category", ""), sub=r.get("Subcategory", ""),
                 era=r.get("Era") or "Any", real=real, short=short, long=long_, neg=r.get("Negative", ""),
                 subject=r.get("Subject") or "Main", layer=r.get("Layer") or "Base Style",
                 drawn=(r.get("Drawn_As") or "Unisex").strip().title())
        if d["layer"] == "Modifier":
            if d["cat"] in mods:
                mods[d["cat"]].append(d)
        else:
            styles.append(d)
    hyper = []
    for r in data.get("Hyperstyles", []):
        name, text = r.get("Style Name"), r.get("Hyper_Prompt", "")
        if not name or not text:
            continue
        try:
            real = int(float(r.get("Realism (1-5)") or 3))
        except ValueError:
            real = 3
        hyper.append(dict(id=r.get("ID", ""), name=name, cat=r.get("Category", ""), sub=r.get("Subcategory", ""),
                          era=r.get("Era") or "Any", real=real, short=text, long=text, neg=r.get("Negative", ""),
                          subject=r.get("Subject") or "Main", layer="Hyperstyle",
                          drawn=(r.get("Drawn_As") or "Unisex").strip().title()))
    # v7: artists live only in Styles (Subcategory = Artist); they show in Style mode and in 🖌 Artist mode (blend)
    artists = [dict(ID=r.get("ID", ""), Name=r.get("Style Name", ""), Category=r.get("Category", ""),
                    Era=r.get("Era", ""), Subject=r.get("Subject", ""),
                    Short_Prompt=r.get("Short Version", "").rstrip(". "), Long_Prompt=r.get("Long Version", ""))
               for r in data.get("Styles", []) if r.get("Subcategory") == "Artist" and r.get("Style Name")]
    presets = [dict(id=r.get("ID", ""), name=r.get("Name", ""), short=r.get("Short_Prompt", ""),
                    long=r.get("Long_Prompt", "")) for r in data.get("Presets", []) if r.get("Name")]
    positions = {}
    for r in data.get("Style_Positions", []):
        p, t = r.get("Position"), r.get("Template", "")
        if p:
            positions[p] = None if p.lower().startswith("custom") else t.replace("\\n", "\n")
    subjects = sorted({r["subject"] for r in styles + hyper}, key=lambda x: (x != "Main", x))
    return dict(error=err, styles=styles, hyper=hyper, mods=mods, presets=presets, subjects=subjects, artists=artists,
                lighting=data.get("Lighting", []), moods=data.get("Moods", []),
                positions=positions or DEFAULT_POSITIONS)


def build_options(lib):
    key = id(lib)
    hit = _OPTS.get("v")
    if hit and hit[0] == key:
        return hit[1]
    value = _build_options(lib)
    _OPTS["v"] = (key, value)
    return value


_OPTS = {}


def _build_options(lib):
    """Modifier dropdowns: 'Subcategory | Name' (grouped random), plus Lighting and Mood."""
    opts = {}
    for c in MODIFIER_CATEGORIES:
        rows = sorted(lib["mods"][c], key=lambda d: d["sub"])
        entries = [(f"{d['sub']}{SEP}{d['name']}" if d["sub"] else d["name"], dict(d, ID=d["id"])) for d in rows]
        opts[c] = Options(entries)
    for key, rows in (("Lighting", lib["lighting"]), ("Mood", lib["moods"])):
        entries = [(hier_label(r, "Umbrella", "Variant"), r) for r in rows]
        opts[key] = Options(entries)
    opts["Artist"] = Options([(hier_label(r, "Category", "Name"), r) for r in lib["artists"]])
    return opts


def artist_keys():
    return [f"artist_{i}" for i in range(1, ARTIST_SLOTS + 1)]


def by_name_or_id(rows, value):
    v = clean(value)
    hit = next((r for r in rows if r["name"] == v), None)
    return hit or next((r for r in rows if r["id"] and r["id"].upper() == v.upper()), None)


def mod_key(cat):
    return re.sub(r"[^a-z0-9]+", "_", cat.lower()).strip("_")


def comp_keys():
    return [f"composition_{i}" for i in range(1, COMPOSITION_SLOTS + 1)]


def public_data():
    lib = library()
    return {
        "error": lib["error"],
        "subjects": lib["subjects"],
        "presets": [STAR + p["name"] for p in lib["presets"]],
        "rows": [dict(n=r["name"], c=r["cat"], s=r["sub"], j=r["subject"], e=r["era"], r=r["real"],
                      g=r.get("drawn", "Unisex"), hs=1 if r["short"] else 0, hl=1 if r["long"] else 0) for r in lib["styles"]],
        "hyper": [dict(n=r["name"], c=r["cat"], s=r["sub"], j=r["subject"], e=r["era"], r=r["real"],
                       g=r.get("drawn", "Unisex"), hs=1, hl=1)
                  for r in lib["hyper"]],
    }


# --------------------------------------------------------------------------- helpers
DRAWN = ["Auto", "All", "Female", "Male", "Unisex only"]
_FEM = re.compile(r"\b(woman|women|girl|girls|lady|she|her|female|heroine|queen|princess|goddess|mother|wife|sorceress)\b", re.I)
_MAL = re.compile(r"\b(man|men|boy|boys|gentleman|he|his|him|male|hero|king|prince|god|father|husband|sorcerer)\b", re.I)


def drawn_want(value, prompt=""):
    """'Female' / 'Male' / 'Unisex' / '' (no filter). Auto reads the gender words in the prompt."""
    v = clean(value)
    if v in ("", "All"):
        return ""
    if v == "Unisex only":
        return "Unisex"
    if v in ("Female", "Male"):
        return v
    f, m = len(_FEM.findall(prompt or "")), len(_MAL.findall(prompt or ""))
    return "Female" if f > m else ("Male" if m > f else "")

_ART_INTRO = re.compile(r"^(?:artwork in the style of|artwork in the manner of|an image shaped by the hand of|"
                        r"created in the recognizable approach of|art by|in the style of(?: the)?)\s+.+?"
                        r"(?:,\s*(?:with|known for)\s+|:\s+|,\s+)", re.I)


def artist_traits(row, length):
    """v7: an artist's own text without its opening phrase ('Name: art by Name, ...'), for blending."""
    t = strip_name(pick(row, length)).strip()
    t = _ART_INTRO.sub("", t, count=1).strip()
    return t.rstrip(". ")


def version_ok(r, version):
    if version == "Short only":
        return bool(r["short"])
    if version == "Long only":
        return bool(r["long"])
    return True


def pick_text(r, version):
    if version.startswith("Long"):
        return r["long"] or ("" if version == "Long only" else r["short"])
    return r["short"] or ("" if version == "Short only" else r["long"])


def realism_ok(r, realism, mode):
    if realism == ALL:
        return True
    t = int(realism)
    return r["real"] == t if mode == "Exact" else abs(r["real"] - t) <= 1


def strip_name(text):
    head, sep, tail = text.partition(":")
    return tail.strip() if sep and len(head) <= 80 else text


def finish(text):
    text = (text or "").strip()
    return text if not text or text[-1] in ".!?" else text + "."


def ticked_subjects(lib, kw):
    """Subjects whose checkbox is on. Nothing ticked = every subject (never an empty pool)."""
    on = [s for s in lib["subjects"] if kw.get(SUBJECT_PREFIX + s, s in DEFAULT_SUBJECTS)]
    return on or list(lib["subjects"])


# --------------------------------------------------------------------------- node
class StyleAtlasNode:
    DESCRIPTION = HELP

    @classmethod
    def INPUT_TYPES(cls):
        lib = library()
        base = lib["styles"]
        both = base + lib["hyper"]
        opts = build_options(lib)
        cats = [ALL] + list(dict.fromkeys(r["cat"] for r in both))
        subs = [ALL] + sorted({r["sub"] for r in both if r["sub"]})
        eras = [ALL] + sorted({r["era"] for r in both if r["era"]})
        presets = [RANDOM] + [STAR + p["name"] for p in lib["presets"]]
        styles = [RANDOM] + sorted(r["name"] for r in base)
        hypers = [RANDOM] + sorted(r["name"] for r in lib["hyper"])
        req = {
            "prompt": ("STRING", {"multiline": True, "default": "",
                                  "tooltip": "Your prompt. __name__ is replaced by a random line of wildcards/name.txt"}),
            "mode": (MODES, {"default": BYPASS,
                             "tooltip": "None (bypass) = prompt passes through unchanged (wildcards are still resolved)."}),
            "style": (styles, {"tooltip": "Filtered by the FILTERS section. 🎲 Random = random style from the filtered list."}),
            "hyperstyle": (hypers, {"tooltip": "✦ very long, richly detailed styles (Hyperstyles sheet), filtered by the FILTERS section."}),
            "preset": (presets, {"tooltip": "★ ready-made style combos from the Presets sheet."}),
            "artist_1": (opts["Artist"].values, {"tooltip": "🖌 Artist mode: up to three artists are blended."}),
            "artist_2": (opts["Artist"].values,),
            "artist_3": (opts["Artist"].values,),
            "version": (VERSIONS, {"default": VERSIONS[1]}),
            "section_filters": section(False),
        }
        for s_ in lib["subjects"]:
            req[SUBJECT_PREFIX + s_] = ("BOOLEAN", {"default": s_ in DEFAULT_SUBJECTS,
                                                    "tooltip": f"Include '{s_}' styles. Tick several to mix them."})
        req.update({
            "era": (eras,),
            "realism": (REALISM,),
            "realism_mode": (REALISM_MODE,),
            "category": (cats,),
            "subcategory": (subs,),
            "drawn_as": (DRAWN, {"tooltip": "Portrait & Character styles and character design hyperstyles: Auto follows the gender found in the prompt (woman / man…), "
                                            "Female or Male keep that gender + Unisex designs. Hidden when no gendered design is in the list."}),
            "section_modifiers": section(False),
        })
        for c in MODIFIER_CATEGORIES:
            if c == "Composition":
                for k in comp_keys():
                    req[k] = (opts[c].values,)
            else:
                req[mod_key(c)] = (opts[c].values,)
        req["section_look"] = section(False)
        req["lighting"] = (opts["Lighting"].values,)
        req["mood"] = (opts["Mood"].values,)
        req["section_advanced"] = section(False)
        req["style_position"] = (list(lib["positions"].keys()),)
        req["include_style_names"] = ("BOOLEAN", {"default": True,
                                                  "tooltip": "Keep the 'Style Name:' prefix of each entry."})
        req["custom_template"] = ("STRING", {
            "multiline": False, "default": "{prompt}, {style}",
            "tooltip": "Used when style_position = Custom template. Placeholders: {prompt} {style} {modifiers} {lighting} {mood}"})
        req["negative"] = (NEGATIVE_MODES, {"default": "Off",
                                            "tooltip": "Auto = a negative prompt matched to the chosen style (negative output)."})
        req["seed"] = seed_input()

        # thumbnails: widget -> {label: ID}
        tm = {"style": {r["name"]: r["id"] for r in base if r["id"]},
              "hyperstyle": {r["name"]: r["id"] for r in lib["hyper"] if r["id"]},
              "preset": {STAR + p["name"]: p["id"] for p in lib["presets"] if p["id"]}}
        for c in MODIFIER_CATEGORIES:
            keys = comp_keys() if c == "Composition" else [mod_key(c)]
            for k in keys:
                tm[k] = opts[c].ids()
        tm["lighting"] = opts["Lighting"].ids()
        tm["mood"] = opts["Mood"].ids()
        for k in artist_keys():
            tm[k] = opts["Artist"].ids()
        register_thumbs(NODE, tm)
        return {"required": req, "optional": {"atlas_preset": (PRESET_TYPE, {
            "tooltip": "Optional: wire 🧭 Atlas Preset here. Unwire it to use this node's own settings again."})}}

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("prompt", "style_text", "info", "negative")
    OUTPUT_TOOLTIPS = ("Full prompt with the style placed in it.", "Only the style text this node added.",
                       "Every choice with its ID, the seed and any warning.",
                       "Negative prompt for this style (empty when negative = Off).")
    FUNCTION = "build"
    CATEGORY = "Style Atlas/Prompt"

    @classmethod
    def VALIDATE_INPUTS(cls, **kwargs):
        # Dropdown labels carry live counts from the JS; values are cleaned in build().
        return True

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return f"{library_mtime(LIBRARY)}:{wildcard_signature()}"

    def build(self, prompt="", mode=BYPASS, seed=0, version=VERSIONS[1], style=RANDOM, preset=RANDOM, hyperstyle=RANDOM,
              era=ALL, realism=ALL, realism_mode="Exact", category=ALL, subcategory=ALL, drawn_as="Auto",
              style_position="Prompt, style", include_style_names=True, custom_template="{prompt}, {style}",
              atlas_preset=None, negative="Off", **kw):
        # ---- 🧭 preset (optional input): its values replace / fill the widgets
        local = dict(kw, mode=mode, style=style, preset=preset, hyperstyle=hyperstyle, version=version, era=era,
                     realism=realism, realism_mode=realism_mode, category=category, subcategory=subcategory,
                     style_position=style_position)
        local, p_info = apply_preset(local, atlas_preset, "style", "mode")
        if p_info:
            subj = local.pop("subjects", None)
            if subj is not None:
                wanted = [x.strip() for x in str(subj).split(",") if x.strip()]
                for key in [k_ for k_ in local if k_.startswith(SUBJECT_PREFIX)]:
                    local[key] = False
                for w in wanted:
                    local[SUBJECT_PREFIX + w] = True
        mode, style, preset, hyperstyle = local.pop("mode"), local.pop("style"), local.pop("preset"), local.pop("hyperstyle")
        version, era, realism = local.pop("version"), local.pop("era"), local.pop("realism")
        realism_mode, category, subcategory = local.pop("realism_mode"), local.pop("category"), local.pop("subcategory")
        style_position = local.pop("style_position")
        kw = local
        prompt, wc_log = expand_wildcards(prompt or "", seed, "style_prompt")
        mode = clean(mode)
        if mode in (BYPASS, NONE, ""):
            return (prompt, "", "\n".join(["Style Atlas: bypassed"] + wc_log), "")
        lib = library()
        if lib["error"] and not (lib["styles"] or lib["hyper"]):
            return (prompt, "", f"⚠ {lib['error']}", "")
        version = clean(version)
        realism, era = clean(realism), clean(era)
        category, subcategory = clean(category), clean(subcategory)
        style, preset, hyperstyle = clean(style), clean(preset), clean(hyperstyle)
        rng = random.Random(seed)
        info, parts = list(p_info), []
        neg_parts = []
        L = "Long" if version.startswith("Long") else "Short"
        subjects = ticked_subjects(lib, kw)
        want = drawn_want(drawn_as, prompt)
        if want:
            info.append(f"drawn as: {want}" + (" (auto from prompt)" if clean(drawn_as).startswith("Auto") else ""))

        def filtered(rows, check_version=True, ref=None):
            # v6: a filter value that does not exist for these rows (left over from another mode) is ignored.
            # v7: in Random (all sources) the check uses styles + hyperstyles together (ref), so a category that
            # only exists in one sheet filters that sheet and empties the other instead of being ignored.
            ref = ref or rows
            cats = {r["cat"] for r in ref}
            subs_ = {r["sub"] for r in ref}
            eras_ = {r["era"] for r in ref}
            gendered = any(r.get("drawn") in ("Female", "Male") for r in rows)
            cat = category if category in cats else ALL
            sub = subcategory if subcategory in subs_ else ALL
            er = era if era in eras_ else ALL
            return [r for r in rows
                    if r["subject"] in subjects
                    and realism_ok(r, realism, realism_mode)
                    and (er == ALL or r["era"] == er)
                    and (cat == ALL or r["cat"] == cat)
                    and (sub == ALL or r["sub"] == sub)
                    and (not want or not gendered or r.get("drawn", "Unisex") in (want, "Unisex"))
                    and (not check_version or version_ok(r, version))]

        both = lib["styles"] + lib["hyper"] if clean(mode) == RANDOM_ALL else None
        pool = filtered(lib["styles"], ref=both)
        hpool = filtered(lib["hyper"], check_version=False, ref=both)

        # ---- 🎲 Random (all sources): one draw over the filtered styles + hyperstyles + every preset
        if mode == RANDOM_ALL:
            n_s, n_h, n_p = len(pool), len(hpool), len(lib["presets"])
            k = rng.randrange(n_s + n_h + n_p) if (n_s + n_h + n_p) else -1
            if 0 <= k < n_s:
                mode, style = MODE_STYLE, pool[k]["name"]
            elif n_s <= k < n_s + n_h:
                mode, hyperstyle = MODE_HYPER, hpool[k - n_s]["name"]
            elif k >= n_s + n_h:
                mode, preset = MODE_PRESET, STAR + lib["presets"][k - n_s - n_h]["name"]
            info.append(f"random source → {mode}")

        # ---- base style / preset
        if mode == MODE_PRESET:
            presets = lib["presets"]
            p = (rng.choice(presets) if presets else None) if preset == RANDOM else \
                next((p for p in presets if STAR + p["name"] == preset), None)
            if not p and preset != RANDOM:
                p = next((x for x in presets if x["id"] and x["id"].upper() == clean(preset).upper()), None)
            if p:
                parts.append(finish(pick({"Short_Prompt": p["short"], "Long_Prompt": p["long"]}, L)))
                info.append(f"Preset: {p['name']} [{p['id']}]")
                neg_parts.append(style_negative("", "", p["name"] + " " + p["short"], 3))
            else:
                info.append("⚠ Preset: nothing selected")
        elif mode == MODE_STYLE:
            if style == RANDOM:
                chosen = rng.choice(pool) if pool else None
            else:
                chosen = by_name_or_id(lib["styles"], style)
            if chosen:
                neg_parts.append(style_negative(chosen["cat"], chosen["sub"], chosen["name"], chosen["real"], chosen.get("neg", "")))
                t = pick_text(chosen, version)
                parts.append(finish(t if include_style_names else strip_name(t)))
                info.append(f"Style: {chosen['name']} [{chosen['id']}] ({chosen['cat']} / {chosen['sub']}, "
                            f"pool {len(pool)} in {', '.join(subjects)})")
            else:
                info.append("⚠ Style: none matched the current filters")
        elif mode == MODE_HYPER:
            if hyperstyle == RANDOM:
                chosen = rng.choice(hpool) if hpool else None
            else:
                chosen = by_name_or_id(lib["hyper"], hyperstyle)
            if chosen:
                neg_parts.append(style_negative(chosen["cat"], chosen["sub"], chosen["name"], chosen["real"], chosen.get("neg", "")))
                t = chosen["long"]
                parts.append(finish(t if include_style_names else strip_name(t)))
                info.append(f"Hyperstyle: {chosen['name']} [{chosen['id']}] ({chosen['cat']} / {chosen['sub']}, "
                            f"pool {len(hpool)} in {', '.join(subjects)})")
            else:
                info.append("⚠ Hyperstyle: none matched the current filters (tick Portrait & Character for Character Design)")
        elif mode == MODE_ARTIST:
            a_opts = build_options(lib)["Artist"]
            picked = []
            for k in artist_keys():
                label, row = a_opts.resolve(kw.get(k, NONE), seed, k)
                if row:
                    picked.append(row)
                    info.append(f"Artist: {label} [{row.get('ID', '')}]")
            if not picked:
                label, row = a_opts.resolve(RANDOM, seed, "artist_auto")
                if row:
                    picked.append(row)
                    info.append(f"Artist (random): {label} [{row.get('ID', '')}]")
            if len(picked) == 1:
                parts.append(finish(pick(picked[0], L)))
            elif picked:
                names = [r["Name"] for r in picked]
                lead = ", ".join(names[:-1]) + " and " + names[-1]
                traits = "; ".join(artist_traits(r, L) for r in picked)
                parts.append(finish(f"Artwork blending the styles of {lead}: {traits}"))
            for r in picked:
                neg_parts.append(style_negative(r.get("Category", ""), "", r.get("Name", ""), 3))

        # ---- modifiers
        opts = build_options(lib)
        mod_parts = []
        for c in MODIFIER_CATEGORIES:
            keys = comp_keys() if c == "Composition" else [mod_key(c)]
            for k in keys:
                label, row = opts[c].resolve(kw.get(k, NONE), seed, k)
                if row:
                    t = pick_text(row, version)
                    mod_parts.append(finish(t if include_style_names else strip_name(t)))
                    info.append(f"{c}: {label} [{row['id']}]")
        extra = {}
        for key, okey in (("lighting", "Lighting"), ("mood", "Mood")):
            label, row = opts[okey].resolve(kw.get(key, NONE), seed, key)
            extra[key] = finish(pick(row, L)) if row else ""
            if row:
                info.append(f"{okey}: {label} [{row.get('ID', '')}]")
        modifiers = " ".join(mod_parts)
        style_main = " ".join(parts)
        style_text = " ".join(x for x in (style_main, modifiers, extra["lighting"], extra["mood"]) if x)
        style_text, wc2 = expand_wildcards(style_text, seed, "style_text")  # libraries may hold wildcards too
        wc_log += wc2

        # ---- assemble
        p = prompt.strip()
        pos = clean(style_position)
        tpl = lib["positions"].get(pos, "{prompt}, {style}")
        if tpl is None:  # custom
            tpl = custom_template or "{prompt}, {style}"
            if any(x in tpl for x in ("{modifiers}", "{lighting}", "{mood}")):
                out = (tpl.replace("{prompt}", p).replace("{style}", style_main)
                       .replace("{modifiers}", modifiers).replace("{lighting}", extra["lighting"])
                       .replace("{mood}", extra["mood"]))
            else:
                out = tpl.replace("{prompt}", p).replace("{style}", style_text)
        elif not p:
            out = style_text
        elif not style_text:
            out = p
        else:
            pp = p.rstrip(" .,") if ("{prompt}," in tpl or "{prompt}." in tpl) else p
            out = tpl.replace("{prompt}", pp).replace("{style}", style_text)
        out = "\n".join(re.sub(r"[ \t]+", " ", line).replace(" ,", ",").replace("..", ".").strip()
                        for line in out.split("\n")).strip()
        info.insert(0, f"seed {seed} · {version} · {mode}")
        neg = merge_negative(*neg_parts) if clean(negative) == "Auto" else ""
        if neg:
            info.append(f"negative: {neg}")
        return (strip_tokens(out), strip_tokens(style_text), "\n".join(info + wc_log), neg)


# --------------------------------------------------------------------------- API for the JS
try:
    from server import PromptServer
    from aiohttp import web

    @PromptServer.instance.routes.get("/style_atlas/data")
    async def _style_atlas_data(request):
        return web.json_response(public_data())
except Exception:
    pass

NODE_CLASS_MAPPINGS = {NODE: StyleAtlasNode}
NODE_DISPLAY_NAME_MAPPINGS = {NODE: "🎨 Style Atlas"}
