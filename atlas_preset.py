"""
🧭 Atlas Preset - one dropdown that sets Character + Setting + Style together, plus a 🧪 test-prompt library.
v5.2: one row per look (Workflow_Presets) + a subject-only 'variation' dropdown (Variations sheet),
filtered by the look's Variation_Set (Woman 20s, Man 40s, Brunette, Elf Ranger...).
Two ways to use it (no mode switch needed):
* On its own: the `prompt` output is the full prompt, built from the three Atlas libraries.
* Wired: connect `atlas_preset` to the optional input of 🧑 Character / 🏞️ Setting / 🎨 Style Atlas.
  Unwire it to get each node's own settings back.
Presets live in atlas_presets_library.xlsx (Workflow_Presets, Variations, Test_Prompts sheets).
"""
import random
try:
    from .atlas_core import (strip_tokens, NONE, BYPASS, RANDOM, SEP, Options, clean, hier_label, pick, load_workbook_dict,
                             library_mtime, register_thumbs, expand_wildcards, wildcard_signature, seed_input,
                             section, memo_library, PRESET_TYPE, OVERRIDES, parse_spec, merge_negative, NEGATIVE_MODES)
    from .character_atlas import CharacterAtlas
    from .setting_atlas import SettingAtlas
    from .style_atlas import StyleAtlasNode
except ImportError:
    from atlas_core import (strip_tokens, NONE, BYPASS, RANDOM, SEP, Options, clean, hier_label, pick, load_workbook_dict,
                            library_mtime, register_thumbs, expand_wildcards, wildcard_signature, seed_input,
                            section, memo_library, PRESET_TYPE, OVERRIDES, parse_spec, merge_negative, NEGATIVE_MODES)
    from character_atlas import CharacterAtlas
    from setting_atlas import SettingAtlas
    from style_atlas import StyleAtlasNode

LIBRARY = "atlas_presets_library.xlsx"
NODE = "AtlasPreset"
MODE_PRESET, MODE_TEST, MODE_SWEEP = "🧭 Workflow preset", "🧪 Test prompt", "🧪 Test sweep"
MODES = [BYPASS, MODE_PRESET, MODE_TEST, MODE_SWEEP]
ALL = "All"
DIFFICULTY = [ALL, "1", "2", "3", "4", "5", "1-2", "3-5", "4-5"]
VAR_DEFAULT = "Default"
NO_SET = ("", "—", "-", "None")
PLACEHOLDER = "{subject}"
LEGACY_SEP = " — "          # v1.1 labels were 'Look — Variation'

HELP = """🧭 Atlas Preset sets Character + Setting + Style together.
• mode: 🧭 Workflow preset picks a ready-made look (LinkedIn headshot, bathroom mirror selfie, anime key visual…). 🧪 Test prompt picks a prompt from the model-testing library (hands, text, counting, anatomy…). 🧪 Test sweep walks through the test library one prompt per run.
• variation: the subject of the look (Woman 20s, Man 40s, Brunette, Elf Ranger…). The list only shows the variations of the chosen look. Default = the look's default subject, 🎲 Random = any variation of that look. Looks without people (landscapes, products, cars, buildings) have no variation.
• Use it ALONE: plug the prompt output into your text encoder. The three Atlas nodes are not needed.
• Or WIRE it: connect atlas_preset to the optional atlas_preset input of Character / Setting / Style Atlas, and chain them as usual. Unwire to get each node's own settings back.
• Use one way or the other: if you plug the prompt output AND wire the nodes, the look is applied twice.
• prompt: your subject. Empty = the look's subject filled with the chosen variation (long or short). A prompt you type replaces the variation.
• apply_preset_to_tests: in test modes, also dress the test prompt with the chosen workflow preset.
• override: 'Preset wins' replaces the nodes' settings, 'Only fill empty settings' keeps what you chose and fills the rest.
• Test sweep: set sweep_index to 'increment' (control after generate) and queue as many runs as you want.
• negative: Auto gathers the negatives of the three parts.
• label (v8): the resolved look and variation, e.g. 'Sport | Boxer · Man 30s', for file names or PNG metadata. The variation's gender is passed to Character Atlas (gendered outfits swap to their counterpart).
• Edit atlas_presets_library.xlsx: one row per look (three spec cells 'widget=value; widget=value'), one row per variation."""


def _lib():
    return memo_library(LIBRARY, _build_lib)


def _build_lib():
    data, err = load_workbook_dict(LIBRARY)
    looks = data.get("Workflow_Presets", [])
    wp = Options([(hier_label(r, "Group", "Name"), r) for r in looks])
    # variations: {set: {name: row}} (order kept)
    var_sets = {}
    for r in data.get("Variations", []):
        vs, name = r.get("Variation_Set", ""), r.get("Variation", "")
        if vs and name:
            var_sets.setdefault(vs, {})[name] = r
    var_values = [VAR_DEFAULT, RANDOM] + list(dict.fromkeys(n for d in var_sets.values() for n in d))
    tests = data.get("Test_Prompts", [])
    tp = Options([(hier_label(r, "Category", "Name"), r) for r in tests])
    cats = [ALL] + list(dict.fromkeys(r.get("Category", "") for r in tests if r.get("Category")))
    # legacy 'Look — Variation' names from v1.1 workflows
    legacy = {}
    for label, r in wp.map.items():
        legacy[label] = label
        legacy[r.get("Name", "")] = label
    return dict(wp=wp, tp=tp, tests=tests, cats=cats, err=err, var_sets=var_sets, var_values=var_values,
                legacy=legacy)


def _diff_ok(row, diff):
    if diff == ALL:
        return True
    try:
        d = int(float(row.get("Difficulty") or 0))
    except ValueError:
        return False
    if "-" in diff:
        a, b = diff.split("-")
        return int(a) <= d <= int(b)
    return d == int(diff)


def _fill(template, subject):
    """'{subject} taking a mirror selfie' + 'A young woman...' -> 'A young woman ... taking a mirror selfie'."""
    t = (template or "").strip()
    s = (subject or "").strip()
    if PLACEHOLDER not in t:
        return t
    if t == PLACEHOLDER:
        return s
    s = s.rstrip(" .")
    if t.find(PLACEHOLDER) > 0 and s:
        s = s[0].lower() + s[1:]
    i = t.find(PLACEHOLDER)
    rest = t[i + len(PLACEHOLDER):]
    if i == 0 and rest[:2].strip()[:1].islower() and " with " in s:   # '... with long hair, taking a selfie'
        t = PLACEHOLDER + "," + rest
    out = t.replace(PLACEHOLDER, s).strip()
    return out[0].upper() + out[1:] if out else out


def resolve_variation(lib, row, value, seed):
    """Return (variation_name, variation_row) for a look row. (None, None) for looks without variations."""
    vs = row.get("Variation_Set", "")
    pool = lib["var_sets"].get(vs) if vs not in NO_SET else None
    if not pool:
        return None, None
    v = clean(value)
    if RANDOM in v:
        name = random.Random(f"{seed}:variation").choice(list(pool))
    elif v in pool:
        name = v
    else:
        name = row.get("Default_Variation", "")
        if name not in pool:
            name = next(iter(pool))
    return name, pool[name]


def variation_gender(vrow):
    """v8: 'Female' / 'Male' / '' from the Variations sheet (Gender column, or the words of the subject)."""
    if not vrow:
        return ""
    g = clean(vrow.get("Gender", ""))
    if g in ("Female", "Male"):
        return g
    if g:
        return ""
    import re
    t = f"{vrow.get('Variation', '')} {vrow.get('Subject_Long', '')}"
    f = len(re.findall(r"\b(woman|girl|she|her|female|lady|sorceress|princess|queen)\b", t, re.I))
    m = len(re.findall(r"\b(man|boy|he|his|male|gentleman|king|prince)\b", t, re.I))
    return "Female" if f > m else ("Male" if m > f else "")


def preset_dict(row, override, seed, subject_short="", subject_long="", gender=""):
    if not row:
        return None
    char = parse_spec(row.get("Character_Spec"))
    if gender and "gender" not in char and char.get("source", "") == "Custom":
        char["gender_hint"] = gender          # filters gendered outfits / pronouns, never adds words
    return {"id": row.get("ID", ""), "name": row.get("Name", ""), "override": override, "seed": seed,
            "character": char, "setting": parse_spec(row.get("Setting_Spec")),
            "style": parse_spec(row.get("Style_Spec")), "subject_hint": subject_short,
            "subject_short": subject_short, "subject_long": subject_long}


class AtlasPreset:
    DESCRIPTION = HELP

    @classmethod
    def INPUT_TYPES(cls):
        lib = _lib()
        wp, tp = lib["wp"], lib["tp"]
        req = {
            "prompt": ("STRING", {"multiline": True, "default": "",
                                  "tooltip": "Your subject. Empty = the look's subject with the chosen variation. __wildcards__ work."}),
            "mode": (MODES, {"default": BYPASS}),
            "workflow_preset": (wp.values, {"tooltip": "Ready-made Character + Setting + Style look."}),
            "variation": (lib["var_values"], {"default": VAR_DEFAULT,
                                              "tooltip": "Subject of the look (Woman 20s, Man 40s…). Only the variations of the chosen look are listed."}),
            "test_prompt": (tp.values, {"tooltip": "Prompt from the 🧪 model-testing library."}),
            "test_category": (lib["cats"], {"tooltip": "Limits 🎲 Random and the sweep to one category."}),
            "difficulty": (DIFFICULTY, {"tooltip": "1 = easy … 5 = very hard."}),
            "sweep_index": ("INT", {"default": 0, "min": 0, "max": 99999, "control_after_generate": True,
                                    "tooltip": "Test sweep: set to increment and queue several runs."}),
            "apply_preset_to_tests": ("BOOLEAN", {"default": False, "tooltip": "Dress the test prompt with the workflow preset."}),
            "section_advanced": section(False),
            "prompt_length": (["Long", "Short"], {"tooltip": "Long = described sentences (Krea 2, Flux). Short = compact."}),
            "override": (OVERRIDES, {"tooltip": "How a wired node merges the preset with its own settings."}),
            "negative": (NEGATIVE_MODES, {"default": "Off"}),
            "seed": seed_input(),
        }
        register_thumbs(NODE, {"workflow_preset": wp.ids(), "test_prompt": tp.ids()})
        return {"required": req}

    RETURN_TYPES = ("STRING", "STRING", PRESET_TYPE, "STRING", "STRING")
    RETURN_NAMES = ("prompt", "negative", "atlas_preset", "info", "label")
    OUTPUT_TOOLTIPS = ("Full prompt (use this alone, OR wire atlas_preset to the Atlas nodes).",
                       "Negative prompt (empty when negative = Off).",
                       "Wire to the optional atlas_preset input of Character / Setting / Style Atlas.",
                       "Every choice with its ID, the seed and any warning.",
                       "v8: resolved names, e.g. 'Sport | Boxer · Man 20s' (never 🎲 Random). Use it in a filename or PNG metadata.")
    FUNCTION = "build"
    CATEGORY = "Style Atlas/Prompt"

    @classmethod
    def VALIDATE_INPUTS(cls, **kwargs):
        return True

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return "|".join(str(library_mtime(x)) for x in (LIBRARY, "style_atlas_library.xlsx", "character_atlas_library.xlsx",
                                                       "setting_atlas_library.xlsx")) + wildcard_signature() + str(kwargs.get("sweep_index"))

    def build(self, prompt="", mode=BYPASS, workflow_preset=NONE, variation=VAR_DEFAULT, test_prompt=NONE,
              test_category=ALL, difficulty=ALL, sweep_index=0, apply_preset_to_tests=False, prompt_length="Long",
              override=OVERRIDES[0], negative="Off", seed=0, **_):
        mode = clean(mode)
        if mode in (BYPASS, NONE, ""):
            text, log = expand_wildcards(prompt or "", seed, "preset_prompt")
            return (text, "", None, "\n".join(["Atlas Preset: bypassed"] + log), "")
        lib = _lib()
        wp, tp, tests, err = lib["wp"], lib["tp"], lib["tests"], lib["err"]
        if err:
            return (prompt, "", None, f"⚠ {err}", "")
        L = clean(prompt_length)
        info = [f"{mode} · seed {seed} · {L}"]
        subject = (prompt or "").strip()
        preset = None
        label_out = ""
        use_preset = mode == MODE_PRESET or apply_preset_to_tests

        # ---- 🧪 test prompt
        if mode in (MODE_TEST, MODE_SWEEP):
            cat, diff = clean(test_category), clean(difficulty)
            pool = [r for r in tests if (cat == ALL or r.get("Category") == cat) and _diff_ok(r, diff)]
            row = None
            if mode == MODE_SWEEP:
                row = pool[sweep_index % len(pool)] if pool else None
                if row:
                    info.append(f"sweep {sweep_index % len(pool) + 1} / {len(pool)}")
            else:
                v = clean(test_prompt)
                if RANDOM in v or v in ("", NONE):
                    row = random.Random(f"{seed}:test").choice(pool) if pool else None
                else:
                    _, row = tp.resolve(v, seed, "test")
            if not row:
                return (prompt, "", None, "\n".join(info + ["⚠ no test prompt matched the filters"]), "")
            label_out = f"Test | {row.get('Category')} | {row.get('Name')}"
            info.append(f"Test: {row.get('Category')} | {row.get('Name')} [{row.get('ID')}] · difficulty "
                        f"{row.get('Difficulty')} · tests: {row.get('Tests')}")
            if row.get("Expected"):
                info.append(f"expected: {row.get('Expected')}")
            test_text = pick(row, L)
            subject = f"{test_text} {subject}".strip() if subject else test_text

        # ---- 🧭 workflow preset (+ variation)
        if use_preset:
            value, var_value = clean(workflow_preset), variation
            if value not in wp.map and LEGACY_SEP in value:          # old 'Group | Look — Variation' label
                value, legacy_var = value.split(LEGACY_SEP, 1)
                if clean(variation) in ("", VAR_DEFAULT):
                    var_value = legacy_var
                value = lib["legacy"].get(value, lib["legacy"].get(value.split(SEP)[-1], value))
            label, row = wp.resolve(value, seed, "workflow")
            if row:
                vname, vrow = resolve_variation(lib, row, var_value, seed)
                s_short = _fill(row.get("Subject_Short", ""), vrow.get("Subject_Short", "") if vrow else "")
                s_long = _fill(row.get("Subject_Long", ""), vrow.get("Subject_Long", "") if vrow else "")
                g = variation_gender(vrow) if not subject else ""
                preset = preset_dict(row, clean(override), seed, s_short, s_long, g)
                tag = f" · variation: {vname} [{vrow.get('ID', '')}]" if vrow else ""
                label_out = " + ".join(x for x in (label_out, f"{label}" + (f" · {vname}" if vrow and not subject else "")) if x)
                if g:
                    info.append(f"gender (from variation): {g}")
                info.append(f"Preset: {label} [{row.get('ID', '')}]{tag}")
                if not subject:
                    subject = (s_long or s_short) if L == "Long" else (s_short or s_long)
                    info.append(f"subject ({L.lower()}): {subject}")
                elif vrow and mode == MODE_PRESET:
                    info.append("variation ignored: the prompt box gives the subject")
            elif mode == MODE_PRESET:
                info.append("⚠ no workflow preset selected")

        subject, wc = expand_wildcards(subject, seed, "preset_subject")
        info += wc
        if not preset:
            return (strip_tokens(subject), "", None, "\n".join(info), label_out)

        # ---- standalone build: Character → Setting → Style (same code as the nodes)
        lone = dict(preset, override=OVERRIDES[0])
        negs = []
        text = subject
        common = {"prompt_length": L}
        char_kw = dict(common)
        if preset["character"].get("source", "") == "Custom" and "character_position" not in preset["character"]:
            char_kw["character_position"] = "Prompt, Character"   # layers only (pose, skin…): subject first
            if text and text[-1] not in ".!?":
                text += "."
        try:
            out = CharacterAtlas().build(prompt=text, source=BYPASS, seed=seed, atlas_preset=lone,
                                         negative=negative, **char_kw)
            text, negs = out[0], negs + [out[3]]
            info += [f"  character · {x}" for x in out[2].split("\n") if x and "bypassed" not in x]
            out = SettingAtlas().build(prompt=text, source=BYPASS, seed=seed + 1, atlas_preset=lone,
                                       negative=negative, **common)
            text, negs = out[0], negs + [out[3]]
            info += [f"  setting · {x}" for x in out[2].split("\n") if x and "bypassed" not in x]
            version = "Long (fallback Short)" if L == "Long" else "Short (fallback Long)"
            out = StyleAtlasNode().build(prompt=text, mode=BYPASS, seed=seed + 2, version=version,
                                         atlas_preset=lone, negative=negative)
            text, negs = out[0], negs + [out[3]]
            info += [f"  style · {x}" for x in out[2].split("\n") if x and "bypassed" not in x]
        except Exception as e:  # never break the graph
            info.append(f"⚠ build failed: {e}")
        neg = merge_negative(*negs) if clean(negative) == "Auto" else ""
        text = strip_tokens(text)
        info.append(f"final prompt: {text}")
        return (text, neg, preset, "\n".join(info), label_out)


try:
    from server import PromptServer
    from aiohttp import web

    @PromptServer.instance.routes.get("/atlas_preset/data")
    async def _atlas_preset_data(request):
        lib = _lib()
        sets = lib["var_sets"]
        return web.json_response({
            "error": lib["err"],
            "presets": {k: {"character": parse_spec(r.get("Character_Spec")), "setting": parse_spec(r.get("Setting_Spec")),
                            "style": parse_spec(r.get("Style_Spec"))} for k, r in lib["wp"].map.items()},
            # look label -> list of its variation names ([] = no variation)
            "variations": {k: list(sets.get(r.get("Variation_Set", ""), {}).keys())
                           for k, r in lib["wp"].map.items()},
            "defaults": {k: r.get("Default_Variation", "") for k, r in lib["wp"].map.items()},
        })
except Exception:
    pass

NODE_CLASS_MAPPINGS = {NODE: AtlasPreset}
NODE_DISPLAY_NAME_MAPPINGS = {NODE: "🧭 Atlas Preset"}
