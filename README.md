# 🎨 Style Atlas for ComfyUI — v8.0

**Build rich, readable prompts from dropdowns instead of typing them.**
Style Atlas is a set of five ComfyUI nodes that write your prompt for you, piece by piece:

| Node | What it decides | In one line |
|---|---|---|
| 🧑 **Character Atlas** | **Who** is in the image | Known characters, roles, or a fully custom person: face, hair, outfit, accessories, expression, pose |
| 🏞️ **Setting Atlas** | **Where** it happens | 724 locations, studios, simple backgrounds, famous places, anime settings, plus time of day, weather, lighting |
| 🎨 **Style Atlas** | **How** it looks | 1,660 styles, 1,025 hyperstyles, 692 artists you can blend, and quality, genre, palette, composition, lighting and mood layers |
| 🧭 **Atlas Preset** | **A whole look in one click** | 212 ready-made looks (LinkedIn headshot, mirror selfie, tarot card, magazine cover…) with a separate subject menu |
| 🖼 / 💾 **Thumbnail nodes** | Previews | Generate and save a small picture for every dropdown entry, shown when you hover it |

Everything lives in **four Excel files**. Open them, add a row, save, queue again — no code, no restart.

The prompts are written as natural sentences, tuned for modern models that read language well (**Krea 2, Flux, Qwen-Image, Kroma**). A *Short* version is always there for SDXL / Pony / Illustrious.

---

## Contents
- [Install](#install)
- [Quick start (2 minutes)](#quick-start-2-minutes)
- [🎨 Style Atlas](#-style-atlas)
- [🧑 Character Atlas](#-character-atlas)
- [🏞️ Setting Atlas](#️-setting-atlas)
- [🧭 Atlas Preset](#-atlas-preset)
- [🃏 Wildcards](#-wildcards)
- [🖼 Thumbnails](#-thumbnails)
- [Editing the libraries](#editing-the-libraries)
- [What's new in v8](#whats-new-in-v8)
- [Troubleshooting](#troubleshooting)

---

## Install

1. Copy the `Style_Atlas` folder into `ComfyUI/custom_nodes/`
   (the folder must contain `__init__.py` directly), or:
   ```bash
   cd ComfyUI/custom_nodes
   git clone https://github.com/atlasimp/Style_Atlas
   ```
2. Install the only dependency, **openpyxl**, in the Python that runs ComfyUI:
   ```bash
   python -m pip install openpyxl
   # portable ComfyUI on Windows:
   python_embeded\python.exe -m pip install openpyxl
   ```
3. Restart ComfyUI and hard-refresh the browser (**Ctrl+F5**).
4. Right-click the canvas → **Add Node › Style Atlas**.

> Updating from an older version? Replace the whole folder. If you edited the Excel files, keep a copy and move your own rows into the new files.

---

## Quick start (2 minutes)

**The one-click way**
1. Add **🧭 Atlas Preset**.
2. `mode` → **🧭 Workflow preset**.
3. Pick a look in `workflow_preset` (for example *Portrait | LinkedIn Dark*), then a subject in `variation` (*Woman 30s*, *Man 40s*…).
4. Plug the `prompt` output into **CLIP Text Encode**. Done.

**The full-control way**

```
🧑 Character Atlas  →  🏞️ Setting Atlas  →  🎨 Style Atlas  →  CLIP Text Encode
```
Each node takes a `prompt` in and adds its part. Every node starts on **None (bypass)**, so you only switch on what you need.

**Good to know**
- The `info` output lists every choice with its ID and the seed. Plug it into a *Show Text* node to see what was picked.
- Same seed = same result. Change the seed to re-roll every 🎲 Random.
- Type inside an open dropdown to search it.
- Click the small **?** in a node's title bar for its help.

---

## 🎨 Style Atlas

**mode**
| Mode | What it does |
|---|---|
| **Style** | One style from 1,660 (photography, painting, anime, comics, 3D, graphic design…) plus 692 artists |
| **✦ Hyperstyle** | Very long, richly detailed style descriptions (1,025). Best with Krea 2 / Flux |
| **🖌 Artist** | Blend 1 to 3 artists: "Artwork blending the styles of A, B and C: …" |
| **★ Preset** | Ready-made style combos |
| **Modifiers only** | No base style, just the layers below |
| **🎲 Random (all sources)** | One roll across styles, hyperstyles and presets |

**version**: *Long* (rich sentences) or *Short* (compact), with automatic fallback.

**FILTERS** (folded by default, with live counts)
- **Subjects**: tick Main, Portrait & Character, Landscape, Architecture, Product, Automotive. Several can be ticked together.
- **era, realism (1–5), category, subcategory**: each list only shows what is left after the previous filter.
- **drawn_as**: *Auto / Female / Male / Unisex only*. Some character-design styles draw women and men differently. *Auto* reads your prompt (woman, man, girl, boy…) and keeps the matching designs. It only appears when such designs are in the list.
- If a filter hides the style you picked, your choice is kept (it is not reset to Random).

**MODIFIERS**: quality, genre, palette and up to three composition layers (shot size, camera angle, lens…). *"Group | 🎲 Random"* rolls inside one group.

**LIGHTING & MOOD**: 46 lighting setups and 40 moods.

**ADVANCED**
- `style_position`: where the style goes (*Prompt, style* · *Style: … Subject: …* · *Prompt, in the style of …* · custom template with `{prompt} {style} {modifiers} {lighting} {mood}`).
- `include_style_names`: keep or drop the "Style Name:" prefix.
- `negative`: *Auto* writes a negative prompt matched to the style (useful for SDXL / Pony; Krea and Flux mostly ignore negatives).

**Artists**
Every artist is described in five parts — technique, line, colour, light, mood — so a blend actually mixes traits instead of just names. The 692 artists cover classical and modern painting, illustration, comics, manga, webtoon, animation, photography, printmaking, street art, game art, 3D, graphic design, and many non-Western masters (Persian and Mughal miniature, Chinese and Japanese ink, African and Algerian modernists…).

---

## 🧑 Character Atlas

**source**: *Known Character* (827) · *Known Role* (95) · *Preset* (25) · *Custom* · *🎲 Random (all sources)*.

With **Custom** you build a person section by section (each section folds away and shows how many fields are set):
- **IDENTITY**: archetype, gender, age, ethnicity, character type, height, body shape
- **FACE & MAKEUP**: face shape, eyes, nose, lips, skin detail, facial hair, makeup…
- **HAIR**: style and colour
- **EXPRESSION & HANDS**: two blendable expressions with intensity, hand pose, gaze
- **OUTFIT**: an outfit preset, or slot by slot (tops, bottoms, full body, outerwear, footwear), each with colour, fabric, pattern and finish
- **ACCESSORIES**: up to six, each with colour and material
- **POSE**: 257 poses

Slots appear progressively (top 2 only after top 1, and so on), so the node stays small. Adult-only items are skipped automatically for young characters.

---

## 🏞️ Setting Atlas

**source**: *Preset* · *Location* (724) · *Simple Background* (144, including patterns and gradients) · *Studio* (34) · *Known Location* (90) · *Anime Setting* (47).

**LAYERS**: time of day, weather, lighting, condition, decor, palette, population, background blur, frame.
**ADVANCED**: short/long, natural sentences or tags, where the setting goes in the prompt.

---

## 🧭 Atlas Preset

One node that sets Character + Setting + Style together.

- **workflow_preset**: the *look* (lighting, setting, style, pose, framing). 212 looks in groups: Portrait, Influencer & Instagram, Fashion & Beauty, Pinup & Glamour, Anime & Manga, Fantasy, Sci-Fi & Cyberpunk, Sport, Trends, Product & Food, **Cards & Tarot**, **Magazine Covers**…
- **variation**: the *subject* (Woman 20s, Man 40s, Elf Ranger, The Tower, Queen of Hearts…). The list only shows variations that fit the chosen look. *Default* = the look's own subject, *🎲 Random* = any of them.
- **prompt**: leave empty to use the variation, or type your own subject.

**Two ways to use it — pick one:**
1. **Alone**: plug its `prompt` output into your encoder. The other nodes are not needed.
2. **Wired**: connect `atlas_preset` to the optional `atlas_preset` input of Character / Setting / Style Atlas and chain them as usual. The subject is placed first automatically. Unwire to get each node's own settings back.

`override`: *Preset wins* replaces the node's settings, *Only fill empty settings* keeps what you chose.
The **⇢ Apply to linked nodes** button copies the look into the visible dropdowns of the wired nodes, so you can tweak it by hand.

**Outputs**: `prompt` · `negative` · `atlas_preset` · `info` · **`label`** (new in v8: e.g. *"Sport | Boxer · Man 30s"*, always resolved — handy for file names or PNG metadata).

**🧪 Test prompt / Test sweep**: a library of 168 model-testing prompts (hands, text rendering, counting, anatomy, reflections…) with difficulty and expected result. *Test sweep* walks through them one per run: set `sweep_index` to *increment* and queue as many as you want.

---

## 🃏 Wildcards

Write `__name__` in any prompt box and it becomes a random line of `wildcards/name.txt`.
There are 40 files plus 26 character files (`__character/outfit__`, `__character/hairstyle__`…). Each file is written to fit one sentence slot — `inspired by __scifi__`, `lighting is __lighting__`, `wearing __top__` — see `wildcards/README.md`. Add your own `.txt` files; the seed decides which line is picked.

---

## 🖼 Thumbnails

Hover a dropdown entry to see a small preview, if an image exists in `thumbnails/`, named after the ID (`HS0042.jpg`) or the entry's name (`Hair Flip.jpg`).

To make them:
1. **🖼 Atlas Thumbnail Iterator** walks through a library sheet and builds one neutral prompt per entry.
2. **💾 Atlas Save Thumbnail** saves each image with the right name, size and format (JPEG/PNG).
3. `thumbnails/convert.ps1` (Windows + ImageMagick) re-compresses existing images:
   `powershell -ExecutionPolicy Bypass -File .\convert.ps1 -Size 256 -Quality 90`

---

## Editing the libraries

| File | Main sheets |
|---|---|
| `style_atlas_library.xlsx` | Styles (styles + artists + modifiers), Hyperstyles, Presets, Lighting, Moods, Style_Positions |
| `character_atlas_library.xlsx` | Known_Characters, Known_Roles, Presets, Archetypes, Outfits, Outfit_Presets, Poses, Expressions, Accessories… |
| `setting_atlas_library.xlsx` | Presets, Locations, Simple_Backgrounds, Studios, Known_Locations, Anime_Specific, layers… |
| `atlas_presets_library.xlsx` | Workflow_Presets (looks), Variations (subjects), Test_Prompts |

Rules:
- One row = one entry. Keep **IDs unique**. Set **Enabled = No** to hide a row without deleting it.
- Save, then queue again: prompts update immediately. New rows show up in the dropdowns after a browser refresh.
- In Atlas Preset, the three *Spec* cells use `widget=value; widget=value` with the exact dropdown text or the ID (`pose=PS0012`).
- If ComfyUI cannot read a file, close it in Excel first.

---

## What's new in v8

**🧭 Atlas Preset**
- **Gender follows the variation.** A *Man 20s* on a Gymnast or Tennis look no longer comes out as a woman: the Variations sheet has a *Gender* column, and gendered outfit presets swap to their counterpart (Gymnast ↔ Male Gymnast, Figure Skater, Tennis, Lifeguard, Beach Volleyball, Swimmer).
- **Faces are visible in sport looks**: head up, goggles pushed up, breathing to the side, plus "face clearly visible" where needed. Default variations now alternate women and men.
- **New group Cards & Tarot** (6 looks): Tarot de Marseille, Gothic Tarot, Tarot Minor Arcana, Classic Playing Card, Art Deco Playing Card, Fantasy Collectible Card. New variation sets: *Playing Cards* and *Tarot Minor*. (The 22 Major Arcana arrived in v7.)
- **New group Magazine Covers** (6 looks) with real title typography: Fashion, Lifestyle, Retro 70s, Sports, Anime, Pulp Sci-Fi. Change the title text in the look's *Subject* cells.
- **Wired mode keeps the subject**: Character Atlas places the variation subject first.
- **New `label` output** and a "final prompt" line in `info`. A safety net removes any unresolved *🎲 Random* token from every output.

**🎨 Style Atlas** (+23 styles)
- 15 trend styles spotted on Krea 2 / Tensor.Art / Civitai: Sketchy Lofi Anime, Foggy Day Soft Photograph, Soft Brush Illustration, Glow Halo Fantasy Light, Dreamy Blossom Soft Glow, Velvet Tobacco Film Grade, Mirror Fit Check Photo, Teacup Miniature World, Character Concept Sheet, Frosted Crystal and Gold, Metallic Origami Emblem, Manhwa Couture Ballgown Portrait, Moonlit Shoujo Cel, Japanese Pencil Sketch Anime, Cozy Healing Illustration.
- 3 playing-card styles and 5 magazine-cover styles.

**🧑 Character Atlas**
- New men's sportswear (gymnastics singlet and pants, figure skating outfit, tennis shorts, lifeguard tank top) and 5 male outfit presets.

**Since v6 (recap of v7)**: artists rewritten in five parts and +101 new artists; Artists sheet merged into Styles; drawn_as on styles; near-duplicate styles cleaned; Split Lighting and Hyper Dynamic wording fixed for Krea/Kroma; 9 named gacha styles (Genshin Impact, Honkai Star Rail, Blue Archive…); 20 hyper-detailed hyperstyles; 22 real Major Arcana tarot cards. Full details in `CHANGELOG.md`.

---

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Nodes missing | Python problem. Look for `[Style Atlas] … failed to load` in the console. Usually openpyxl is not installed in ComfyUI's Python. |
| Dropdowns not filtered, no counts, sections don't fold | JavaScript problem. Hard-refresh (Ctrl+F5), check F12 › Console. The nodes still work without it. |
| "Permission denied" / library not read | The .xlsx is open in Excel. Close it and queue again. |
| New rows missing from the dropdowns | Refresh the browser (the lists are read when the page loads). |
| Look applied twice | You plugged Atlas Preset's `prompt` **and** wired `atlas_preset` into the nodes. Use one or the other. |

---

*Libraries and prompts are editable and meant to be shared. Issues and suggestions welcome.*
