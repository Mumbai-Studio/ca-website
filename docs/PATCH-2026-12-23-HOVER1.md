# Live patch 2026-12-23-hover1: the picture that follows the mouse over the titles, on touch laptops too

On top of 2026-12-23-sectors2, the version live on 23 December 2026. Built by `tools/patches/make_patch_hover1.py` and packed by
`tools/patches/pack_hover1.py`. The change is mirrored in `src/ca-website.html` (`xiHover`, `xonScan`) in this commit.

Source: Mujib, 23 December 2026: "The image animation that happens when the mouse hovers on the titles are gone. Please reintroduce
them", and his approval of the draft "Hover pictures on titles: draft for review".

## Cause

The code was not removed by an earlier patch; it is the same before and after sectors2. The site asked the device once, at load
(`matchMedia("(hover: hover) and (pointer: fine)")`), and attached nothing if the answer was no. The studio's Surface answers
`hover: none, pointer: coarse, any-pointer: coarse` although mouse events arrive, so the picture never came there. A second fault: the
prerendered pages carry `data-esc="1"` on `#cimg`, which stopped the Escape listener from being attached on every device.

## What changes

- site-7: each pointer decides for itself (`pointerenter`, `pointermove`, `pointerleave`): mouse, trackpad and pen show the picture, a
  finger never does. On a device that calls itself touch, the title under the mouse takes the crimson of the title nearest the middle,
  so one title at a time is crimson. Escape is tracked in the script, not on the element.
- Loader: the new name of site-7; 87 pages name the new loader. Nothing else differs in them. The stylesheet is unchanged.

## Checks (23 December 2026)

- Live baseline: all 87 pages (main content to footer), the loader, site-7 and version.txt read in the studio's browser equal the base.
- Every title hovered on five pages (72 titles), before and after: laptop with mouse 72 and 72; touch laptop with mouse 0 and 72; a finger
  shows no picture on either; Escape hides it (before: no). No script errors.
- Hover, click, open, back, hover, Escape and wheel at 1440, 1024, 1920, 1368 and 912 px: no errors, no sideways scroll.
- On the studio's Surface the same handling was tried on the live Expertise page (Residential): the picture appeared.
- Footers of the 87 pages identical to live, with the three frameworks.
- Lighthouse on one local server, live and patched: Home mobile, median of five, 0.83 and 0.82; Home desktop, median of seven, 0.86 and
  0.89; Work index mobile 0.97 and 0.97; Expertise desktop 1.00 and 0.99, mobile 0.88 and 0.99 (three runs each). Level, within the
  spread of single runs.
- Zip: applied to a copy of the live site it equals the tested build; undo restores every live file byte for byte; 90 checksums match.
- Not checked: browsers other than Chrome. The Work map's dots keep the old rule (on a touch laptop they answer to a click).
