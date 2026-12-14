# Changelog

## v8.0
### 🧭 Atlas Preset (library 1.4)
- Variations: new **Gender** column. The preset sends it to Character Atlas as `gender_hint` (never adds words): gendered outfit presets swap to their counterpart, pronouns follow. Fixes male variations rendered as women in Sport looks.
- Sport looks: default variations alternate women and men; subjects and poses keep the face visible; "gracefully" wording removed.
- New groups **Cards & Tarot** (6 looks; new sets Playing Cards ×6 and Tarot Minor ×6) and **Magazine Covers** (6 looks with masthead and headline text).
- New output **label** (resolved look · variation, never 🎲 Random) and a `final prompt:` line in info.
- Wired mode: Character Atlas puts the preset subject first when the incoming prompt does not contain it.
- Safety net in every node: any unresolved "🎲 Random" / "Group | 🎲 Random" token is removed from the outputs.

### 🧑 Character Atlas
- Outfit_Presets: **Counterpart** column; +5 male presets (OP0051–OP0055); +5 outfits (OF0455–OF0459).

### 🎨 Style Atlas (library 8.0)
- +23 styles: 15 trends (Krea 2 / Tensor.Art / Civitai), 3 playing cards, 5 magazine covers.

## v7.0
### 🎨 Style Atlas (library 7.0)
- **Artists sheet removed.** Artists live only in Styles (Subcategory = Artist): they show in Style mode and 🖌 Artist mode still blends up to three.
- **Artist blending** keeps the intro ("Artwork blending the styles of A, B and C:") and drops each artist's own opening phrase ("Name: art by Name, …").
- **Artist texts cleaned (592 rows):** template filler removed (Influenced by…, "every decision feels unmistakably…", "the handling, finish and mood stay characteristic…", "Look closely and you see"); short prompts now carry every listed trait. Kitbash3D (asset brand, not an artist) deleted.
- **drawn_as now works on Styles:** new `Drawn_As` column, filled for Portrait & Character rows (pinup/glamour/heroine → Female, bishonen/shonen hero → Male, others Unisex).
- **Near-duplicates:** Coraline Stop Motion and Polaroid Photography deleted; 15 styles rewritten so each pair is clearly different (Xieyi / Ink-Wash, Lego Brick / LEGO Minifigure / Playmobil, Cel Shading / NPR, Graphite Realism / Mechanical Pencil, Marvel / Silver Age, Claymation / Wallace and Gromit, Charest / Granov).
- **Literal wording fixed:** Split Lighting Photograph and Lighting › Split Lighting (no more half-black faces), Neon Gel Lighting (no "split lighting"), Hyper Dynamic Energy (no speed streaks / impact framing → no radial lines).
- **+9 gacha styles:** Genshin Impact, Honkai Star Rail, Blue Archive, Arknights, Fate/Grand Order, Azur Lane, Uma Musume, Gacha Chibi SD, Gacha Semi-Realistic 2.5D.
- **+3 tarot styles:** Tarot Card Rider-Waite, Tarot de Marseille, Gothic Tarot Card.
- **+20 hyper-detailed hyperstyles** (HS806–HS825): anime key visual, manga ink page, fantasy book, comic cover, children's book gouache, webtoon, oil portrait, botanical watercolor, Dutch still life, impasto, gongbi, editorial fashion, macro product, film still, wildlife, Pixar-quality 3D, Unreal realism, miniature diorama, vintage engraving poster, Swiss modernist poster.
- **Node fixes:** a style / hyperstyle you picked is no longer silently reset to Random when a filter hides it; Random (all sources) now honors a category that exists in only one sheet; drawn_as is ignored when no gendered row is in the list; Auto re-reads the prompt while you type; FILTERS shows "⚠ 0 left" when nothing matches; dead v6 "stale" code removed.

### 🧭 Atlas Preset (library 1.3)
- **Tarot Card** uses a new **Tarot** variation set: the 22 Major Arcana with their traditional imagery, numeral at the top and title banner at the bottom. Character and Setting are bypassed for this look; style = Tarot Card Rider-Waite.
- Every spec value re-checked against the v7 libraries (0 problems).

## v6.0
### 🎨 Style Atlas (library 6.0)
- **Character design split by how bodies are drawn**: new `Drawn_As` column (Female / Male / Unisex) in Hyperstyles. New **drawn_as** filter (Auto / All / Female / Male / Unisex only). It only appears when gendered character designs are in the list; **Auto** reads the gender words in the prompt (woman, man, girl, boy…).
- **+64 character design hyperstyles**: 55 male (superhero, pinup and beefcake, fashion, shonen, seinen, bishonen, gacha, fantasy painting, game splash, 3D, cartoon, European comics, realism, ink wash…), a **Webtoon** subfamily (romance-fantasy, action manhwa, soft romance, slice of life, chibi reaction, villainess, pastel painterly) and glamour/pinup-inspired female rows.
- **+439 hyperstyles** (tagged "v6: new hyperstyle (test)"), focused on thin categories: printmaking processes, alternative photography, architecture drawing and renders, automotive, product and food, manga and anime production, experimental animation, game art eras, film looks and grades, glitch and internet aesthetics, drawing media, tattoo styles, glass, ceramics, sculpture, paper and textile crafts, posters, album art, vintage print ephemera, scientific imaging, folk and sacred art.
- **+521 artist styles** (Subcategory Artist, 593 in total): painters, illustrators, anime, manga, comics, webtoon, cartoon, animation studios, 3D artists, photographers, printmakers, concept and game artists. Each describes a different focus (brushstrokes, outlines, highlights, contours, stylization, cleanliness).
- Switching mode (Style ↔ Hyperstyle ↔ Random) keeps sublists coherent: a category / subcategory / era that does not exist in the new list falls back to All (UI and Python).

### 🃏 Wildcards (new pack, 64 files, ~2,400 lines)
- Every file is written for one **slot sentence** (first line `# template:`): `inspired by __scifi__`, `style inspired by __style__`, `art by __artist__`, `lighting is __lighting__`, `background is __background__`, `made of __fabric__`, `wearing __top__`…
- New: scifi (concepts, broad and surprising), fantasy, horror, style, fabric, top, bottom, jacket, dress, lingerie, footwear, headwear, outfit, body_type, archetype… No cascading.

### 🧭 Atlas Preset
- Unchanged: looks and subjects are already separate (Workflow_Presets + Variations).


## v5.2
### 🧭 Atlas Preset (library 1.2)
- **One row per look** (211 looks, 200 enabled; IDs LK####) instead of one row per look × subject.
- New **variation** dropdown (Variations sheet, 55 subject-only rows in 11 sets: People, Influencer, Fashion Models, Pinup, Anime, Fantasy, Sci-Fi, Character Design, Athletes, Everyday, Friends). The JS lists only the variations of the chosen look; looks without people have none.
- Subject_Short / Subject_Long of a look are templates with `{subject}`; the chosen variation fills it. A typed prompt replaces the variation.
- New group **Influencer & Instagram** (15 looks: bathroom mirror selfie, beach glamour photoshoot, gym selfie, car selfie, golden hour meadow, coffee shop, hotel getting ready, OOTD, night out flash…).
- Old 'Look — Variation' values in saved workflows are converted automatically.
- Thumbnail Iterator: Workflow_Presets uses Subject_Long; "Style | Artists" removed (artists are in Styles).

### 🎨 Style Atlas (library 5.2)
- **Artists fused into Styles** (72 rows, Subcategory = Artist, ST1803+), each with a Rendering description (outlines, technique, coloring, shading). The 🖌 Artist mode reads them from Styles; the Artists sheet is only a fallback.
- Every Character Design hyperstyle (CD001–CD136) has a "Rendering:" sentence.
- **jewel** removed everywhere (jewel tones, jewel-toned, jewel-like, jewel-box, jewel-bright, like jewels; gem color names). Jewelry subjects kept.

### 🧑 Character Atlas (library 3.4)
- 42 Known_Characters added in v5 removed (incl. G.I. Joe). Okarun fix kept; KC0167 prompt rewritten (it described Conan Edogawa).

### 🏞️ Setting Atlas (library 1.7)
- Palette Jewel Tones → Deep Rich Tones.

## v5.1
### 🧭 Atlas Preset (library 1.1)
- **500 workflow presets** (was 27) in 13 groups that follow what people generate most: Portrait 110, Anime & Manga 70, Fantasy 50, Pinup & Glamour 45, Fashion & Beauty 40, Sci-Fi & Cyberpunk 40, Character Design & Creatures 30, Trends 25, Sport 20, Landscape 20, Product & Food 20, Automotive 15, Architecture & Interior 15.
- Presets now use much more of the three atlases: poses, expressions, gaze, skin detail, makeup, hand poses, archetypes, outfit presets, locations, backdrops, studios, anime settings, known locations, time of day, weather, background blur, styles, hyperstyles, artists, compositions, lighting, moods, genres.
- Every preset has **Subject_Short** and **Subject_Long**; the node uses the one matching prompt_length. Every value was validated against the libraries (0 warnings on 1,000 builds).
- **168 test prompts** (was 82). Short prompts stay short; long prompts are full natural descriptions.

### Consistency between the atlases
- Setting: +46 known locations (90 total, for the franchises present in Known_Characters), +20 anime settings, +22 locations (automotive tracks, roads, garages; sci-fi; fantasy), +10 studios (product, automotive, beauty, runway), +12 palettes matching the Style palettes, +12 presets.
- Character: +26 male archetypes (was 2), +32 outfit presets (office, casual, evening, vintage, subculture, fantasy, sci-fi, anime, traditional), +15 presets.
- Style: +22 style presets (was 8), +6 genres (Sports, Superhero, Martial Arts, Comedy, Mecha, Glamour).
- Character Design hyperstyles: 126 rows now describe the whole face and body as each artist draws it (face shape, nose, mouth, neck, shoulders, proportions, hands), not only the eyes.

### Speed
- Libraries are parsed once and reused until the xlsx changes; grouped dropdowns build in linear time. Big libraries no longer slow every queue.


## v5.0
### New nodes
- **🧭 Atlas Preset**: 27 workflow presets that set Character + Setting + Style at once. Works alone (prompt output) or wired to the new optional `atlas_preset` input of the three Atlas nodes (Preset wins / Only fill empty settings). "⇢ Apply to linked nodes" button.
- **🧪 Test prompts** in Atlas Preset: 82 model-testing prompts (portrait realism, hands and grips, anatomy, prompt following, text, materials, scenes, animals, genres, style range, edge cases) with difficulty, what each tests and the expected result. Test prompt and Test sweep modes.
- **🖼 Atlas Thumbnail Iterator** + **💾 Atlas Save Thumbnail**: generate hover previews for any sheet; size, JPEG/PNG, quality (90), auto chroma (4:4:4 for line art), Lanczos + light sharpening, metadata stripped, naming by ID or by name.

### All nodes
- New **negative** output + `negative` setting (Off / Auto). Style negatives are derived from the style's category, realism and name (grain and blur are not negated for lo-fi / VHS / film styles); an optional *Negative* column overrides it.
- Every dropdown accepts **IDs** as values (presets, wiring).
- Thumbnails can be named after the row name, not only the ID.
- 🔎 Search box in long Atlas dropdowns when ComfyUI does not provide its own filter.

### 🎨 Style Atlas (library 5.0)
- **🖌 Artist** mode + Artists sheet (72 painters, illustrators, photographers and film looks), blend up to 3.
- +55 hyperstyles: 31 detail-focused (automotive, product, food, architecture, landscape, fashion, analog horror, macro) and 24 artist-oriented Character Design styles with precise eye and line descriptions.
- +26 base styles (portrait photography, lo-fi phone realism, pet Renaissance portrait, K-beauty, 90s yearbook, product and automotive…).
- +45 palettes: 20 pro three-color palettes (graphic / UI design) and 25 genre palettes (anime, sci-fi, fantasy, gothic, horror).
- Composition audit: 10 modifiers rewritten so they change framing only (no added roads, rays, doorways, horizons or locations).

### 🧑 Character Atlas (library 3.2)
- **skin_detail** widget (16 rows) and 10 precise ages (Early 20s … 80s).
- **outfit_preset** widget + Outfit_Presets sheet (18 complete looks, fills only empty slots).
- +26 poses (portrait, pinup, fashion, sport, beach, dynamic) and +5 hand poses.
- +42 known characters (G.I. Joe, Solo Leveling, Dune, Wicked, Baldur's Gate 3…); Okarun's franchise fixed (Dandadan).

### 🏞️ Setting Atlas (library 1.5)
- **time_of_day** and **background_blur** layers (new sheets).
- +29 simple backgrounds: art and design patterns, textures, portrait backdrops.
- +22 locations: portrait bokeh backdrops, sport venues, pools and beaches, glamour rooms, fantasy, trends.

### Docs
- README rewritten (installation, first image, presets, testing, thumbnails, convert.ps1, troubleshooting). convert.ps1 now has -Size, -Quality, -Keep.

## v4.0
- Style Atlas: ✦ Hyperstyle mode + Hyperstyles sheet. Character Atlas 3.1: swimwear, bikinis, sportswear, sport accessories; anime gestures moved to Hand_Poses. Setting Atlas 1.4: presets fixed.
