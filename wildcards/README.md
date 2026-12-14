# Wildcards

Write `__name__` in any Atlas prompt (or library cell) and it becomes one random line of `name.txt`. The node's **seed** drives the choice.

Each file is written for one **slot sentence** (its first line, `# template: …`). Every line reads correctly in that sentence, so you can drop a wildcard anywhere the slot fits — even somewhere unexpected: *armor inspired by `__scifi__`* can give "armor inspired by a wormhole".

* No cascading: no file contains another `__wildcard__`.
* Lines starting with `#` are ignored.
* `__profession__` works without the `character/` folder when the name is unique.

| Folder | Wildcard | Slot sentence | Lines |
|---|---|---|---|
| . | `__adjective__` | __adjective__ | 80 |
| . | `__animal__` | __animal__ | 50 |
| . | `__architecture__` | __architecture__ | 27 |
| . | `__art_movement__` | in the spirit of __art_movement__ | 30 |
| . | `__artist__` | art by __artist__ | 106 |
| . | `__background__` | background is __background__ | 66 |
| . | `__camera__` | shot on __camera__ | 20 |
| . | `__camera_angle__` | seen from __camera_angle__ | 11 |
| . | `__color__` | in __color__ tones | 55 |
| . | `__composition__` | composed with __composition__ | 15 |
| . | `__creature__` | __creature__ | 40 |
| . | `__era__` | from __era__ | 24 |
| . | `__fabric__` | made of __fabric__ | 72 |
| . | `__fantasy__` | inspired by __fantasy__ / reminiscent of __fantasy__ | 80 |
| . | `__film_stock__` | on __film_stock__ | 20 |
| . | `__flower__` | __flower__ | 30 |
| . | `__food__` | __food__ | 37 |
| . | `__horror__` | inspired by __horror__ / reminiscent of __horror__ | 71 |
| . | `__landscape__` | __landscape__ | 24 |
| . | `__lens__` | with __lens__ | 16 |
| . | `__lighting__` | lighting is __lighting__ | 60 |
| . | `__location__` | set in __location__ | 60 |
| . | `__material__` | made of __material__ | 76 |
| . | `__medium__` | made with __medium__ | 30 |
| . | `__mood__` | mood is __mood__ | 40 |
| . | `__object__` | holding __object__ | 39 |
| . | `__palette__` | palette of __palette__ | 32 |
| . | `__pattern__` | with a __pattern__ pattern | 38 |
| . | `__scifi__` | inspired by __scifi__ / reminiscent of __scifi__ | 103 |
| . | `__shot_size__` | __shot_size__ | 8 |
| . | `__social_media__` | __social_media__ | 20 |
| . | `__style__` | style inspired by __style__ | 103 |
| . | `__subject__` | __subject__ | 37 |
| . | `__texture__` | with __texture__ texture | 38 |
| . | `__time_of_day__` | at __time_of_day__ | 12 |
| . | `__trend__` | __trend__ | 22 |
| . | `__vehicle__` | __vehicle__ | 28 |
| . | `__weather__` | weather is __weather__ | 21 |
| character | `__accessory__` | with __accessory__ | 36 |
| character | `__age__` | __age__ | 12 |
| character | `__archetype__` | __archetype__ | 39 |
| character | `__body_type__` | with __body_type__ | 10 |
| character | `__bottom__` | wearing __bottom__ | 36 |
| character | `__dress__` | wearing __dress__ | 33 |
| character | `__emotion__` | feeling __emotion__ | 20 |
| character | `__ethnicity__` | __ethnicity__ | 55 |
| character | `__expression__` | with __expression__ | 28 |
| character | `__eyecolor__` | with __eyecolor__ eyes | 10 |
| character | `__fantasy_race__` | __fantasy_race__ | 24 |
| character | `__footwear__` | wearing __footwear__ | 32 |
| character | `__gesture__` | __gesture__ | 18 |
| character | `__haircolor__` | with __haircolor__ hair | 23 |
| character | `__hairstyle__` | with __hairstyle__ | 28 |
| character | `__headwear__` | wearing __headwear__ | 31 |
| character | `__jacket__` | wearing __jacket__ | 34 |
| character | `__lingerie__` | wearing __lingerie__ | 20 |
| character | `__makeup__` | with __makeup__ | 19 |
| character | `__nationality__` | __nationality__ | 38 |
| character | `__outfit__` | wearing __outfit__ | 45 |
| character | `__pose__` | __pose__ | 31 |
| character | `__profession__` | __profession__ | 62 |
| character | `__skin__` | with __skin__ | 14 |
| character | `__superhero_archetype__` | __superhero_archetype__ | 14 |
| character | `__top__` | wearing __top__ | 40 |

## Examples
* `a __adjective__ __archetype__, armor inspired by __scifi__, style inspired by __style__, art by __artist__`
* `__subject__, lighting is __lighting__, background is __background__, mood is __mood__`
* `a woman wearing __top__, __bottom__ and __jacket__ made of __fabric__, __footwear__`
