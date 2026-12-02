# Signature Visual Mechanisms Catalog (8 Curated Native SVG + Morph Recipes)

All 8 recipes below are **100% original geometric & PowerPoint Morph blueprints**. They contain zero third-party template binaries and must always be rendered inside the parent deck's locked palette and typography.

> **Hard Rule**: Pick **at most ONE** mechanism per deck. Every other slide in the deck stays calm, open, and unboxed.

---

## 1. `cutout-hero` — 镂空遮罩开场封面 (Cutout / Boolean Hero Cover)

- **Best for**: Brand/Culture story, Commercial Launch, Keynote opening.
- **Avoid on**: Dense quarterly operating reviews or text-heavy academic defenses.
- **Target pages**: P01 Cover (optional paired P_END closing bookend).
- **Morph required**: Optional (single-slide sculptural impact, or 2-slide zoom-through reveal).
- **SVG Geometry Recipe**:
  - Layer 1 (`z=0`): Full-bleed hero photograph (`1280×720`) selected via `ppt-master` visual selection gate.
  - Layer 2 (`z=1`): Solid matte mask in the deck's locked background color with a bold geometric window (arch, diagonal slash, organic ink opening, or giant typographic mask) revealing 45–60% of the hero photo.
  - Layer 3 (`z=2`): Crisp display title, subtle kicker, and presenter metadata anchored in the clean matte safe zone (contrast ≥ 7:1).
- **Morph Naming Keys** (if using 2-slide zoom-through): `!!cutout_mask`, `!!cutout_photo`, `!!cutout_title`.
- **Anti-pattern**: Never stack neon outer glows, cheap bevels, or 3+ unrelated cutout windows on one cover.

---

## 2. `orbital-toc` — 旋转轨道 / 弧形转盘目录 (Orbital Wheel TOC)

- **Best for**: Multi-chapter storytelling (3–5 sections), Culture/Heritage, Strategic Roadmaps, Product Architecture.
- **Avoid on**: 2-section short decks or data-dense financial tables.
- **Target pages**: P02 TOC + optional chapter divider slides (same orbital arc rotated smoothly across dividers).
- **Morph required**: Yes (`morph` transition between TOC/divider slides).
- **SVG Geometry Recipe**:
  - Anchor a large thin concentric arc (`r=420–520px`, stroke `1.5px` at 25–35% accent opacity) partially cropped off the left or right edge so the canvas retains ≥ 40% breathing whitespace.
  - Place 3–5 chapter nodes along the arc; only the active node gets full accent fill + bold scale (`1.25×`), while inactive nodes remain muted (`45%` opacity).
  - Between section dividers, rotate the marker dot and update the active node coordinates smoothly via Morph.
- **Morph Naming Keys**: `!!orbital_ring`, `!!orbital_pointer`, `!!orbital_node_1..5`.
- **Anti-pattern**: Never squeeze 8+ crowded spokes into a tiny central pie; never add glowing sci-fi HUD rings onto a warm cultural deck.

---

## 3. `spotlight-focus` — 聚光灯焦点切换 (Spotlight Focus Gallery)

- **Best for**: Keynote demos, Product Launch highlights, Deep-dive comparisons (3–4 pillars examined one by one).
- **Avoid on**: Bright classroom K-12 worksheets or formal red-gold government reports.
- **Target pages**: 1 overview slide + 3 consecutive focus slides (Morph sequence).
- **Morph required**: Yes (`morph` transition).
- **SVG Geometry Recipe**:
  - Lay out 3–4 visual/content zones cleanly without heavy borders.
  - Place a translucent radial scrim (`#0F171A` at 55–70% opacity on dark polarity, or warm tinted veil on light polarity) with a soft feathered highlight circle (`!!spotlight_beam`) positioned over the active zone.
  - On each subsequent slide, move `!!spotlight_beam` to the next zone while raising the active zone's opacity to `1.0` and dimming peers to `0.38`.
- **Morph Naming Keys**: `!!spotlight_beam`, `!!spotlight_item_1..4`, `!!spotlight_caption`.
- **Anti-pattern**: Never make dimmed text unreadable on the overview slide; keep spotlight movement strictly left-to-right or clockwise.

---

## 4. `drawer-tabs` — 侧边抽拉分栏卡 (Pull-Out Side Drawer Tabs)

- **Best for**: Work Reports (3–4 pillars), Solution Proposals, Structured Process Breakdowns.
- **Avoid on**: Poetic photo-led cultural stories where cards feel too mechanical.
- **Target pages**: 3–4 sequential expansion slides (one active expanded drawer + 2–3 collapsed index strips).
- **Morph required**: Yes (`morph` transition).
- **SVG Geometry Recipe**:
  - Reserve `72%` width for the active expanded content stage and `28%` width for vertical index strips (`64–76px` wide each) docked on the right (or left) edge.
  - Keep strips ultra-clean: subtle tonal shift of the locked canvas color + thin `1px` edge rule + crisp numeral (`01`..`04`) and short vertical/horizontal label.
  - On slide transition, the next strip widens into the `72%` main stage while the previous stage compresses into a docked strip via Morph.
- **Morph Naming Keys**: `!!drawer_panel_1..4`, `!!drawer_num_1..4`, `!!drawer_title_1..4`.
- **Anti-pattern**: Never put thick rounded borders, drop-shadow bloat, or `left-accent-bar` clichés on the drawer strips.

---

## 5. `morph-timeline` — 镜头平移时间轴 (Panning Morph Timeline)

- **Best for**: History & Heritage origins, Company/Project Milestones, Career Development, Product Roadmaps.
- **Avoid on**: Non-chronological parallel lists.
- **Target pages**: 2–4 consecutive timeline slides panning smoothly left-to-right.
- **Morph required**: Yes (`morph` transition).
- **SVG Geometry Recipe**:
  - Draw a single continuous horizontal axis line (`y=410px`, `1.5px` stroke) spanning across the canvas and extending off-canvas (`x=-640` to `x=1920`).
  - Place 2–3 milestones visibly inside the active viewport (`0..1280px`) and stage the incoming/outgoing milestones just outside the slide bounds (`x < 0` or `x > 1280`) with identical `!!timeline_node_k` names so PowerPoint Morph pans them smoothly like a camera dolly.
  - Highlight the focal milestone with oversized serif/display year numerals (`56–72px`) and an open unboxed caption.
- **Morph Naming Keys**: `!!timeline_axis`, `!!timeline_node_1..6`, `!!timeline_marker`.
- **Anti-pattern**: Never cram 10 dates into a zigzag snake on one cramped slide.

---

## 6. `zoom-carousel` — 焦点放大多图画廊 (Focal Zoom Photo Carousel)

- **Best for**: Photography showcases, Portfolio reviews, Cultural Craft details, Product Hardware angles (3–6 photos).
- **Avoid on**: Text-heavy briefings, academic methodology slides, financial memos.
- **Target pages**: 3–5 sequential showcase slides.
- **Morph required**: Yes (`morph` transition).
- **SVG Geometry Recipe**:
  - Center/off-center hero photo occupies `58–64%` of slide width at full sharpness (`opacity=1.0`, clean subtle radius `8px`), accompanied by a concise editorial caption on one side.
  - Previous and next photos peek from the edges at `55–65%` scale and `0.45` opacity, creating clear spatial continuity.
  - Advancing a slide promotes the incoming edge photo to hero scale via Morph while sliding the outgoing hero toward the trailing edge.
- **Morph Naming Keys**: `!!carousel_photo_1..6`, `!!carousel_caption`, `!!carousel_counter`.
- **Anti-pattern**: Never overlap busy text over un-scrimmed photos; never exceed 6 photos in one carousel run.

---

## 7. `iris-transition` — 圆圈 / 几何虹膜过渡 (Circle Iris Divider)

- **Best for**: Clean section transitions in Modern Editorial, Tech Keynotes, K-12 Courseware, Brand Stories.
- **Avoid on**: Single-section decks without clear chapters.
- **Target pages**: Section divider slides between major chapters.
- **Morph required**: Yes (`morph` transition).
- **SVG Geometry Recipe**:
  - Use a single restrained circular/elliptical field (`!!iris_disc`) rendered in a coordinated tint of the locked accent color (keeping the same dark/light polarity as the deck).
  - Between the preceding content slide (small `18px` anchor dot near the chapter numeral) and the divider slide (expanded `560px` atmospheric circle framing the chapter title), Morph creates a fluid focal bloom without jarring full-screen color flips.
- **Morph Naming Keys**: `!!iris_disc`, `!!iris_chapter_num`, `!!iris_chapter_title`.
- **Anti-pattern**: Never introduce an unrelated bright color that breaks the deck's locked palette.

---

## 8. `shutter-finale` — 上下闭合 / 阶梯收尾 (Shutter & Kinetic Finale)

- **Best for**: Memorable closing / Thank-You slides for Keynotes, Cultural Stories, Graduation/Competition Defenses.
- **Avoid on**: Internal working docs that end on an appendix table.
- **Target pages**: Final 1–2 slides (`P_END-1` → `P_END`).
- **Morph required**: Optional (`morph` from penultimate summary slide into closing frame).
- **SVG Geometry Recipe**:
  - Option 8A (**Shutter Close**): Two clean horizontal framing bands (`!!shutter_top`, `!!shutter_bottom`) glide inward from off-canvas edges to frame a centered single-line closing motto and subtle presenter footer.
  - Option 8B (**Staggered Ascent**): 3 minimal ascending typographic phrases or architectural bars (`!!ascent_1..3`) step upward diagonally with generous negative space (`≥ 55%` open canvas), leading the eye to the closing thesis.
- **Morph Naming Keys**: `!!shutter_top`, `!!shutter_bottom`, `!!finale_thesis`, `!!finale_meta`.
- **Anti-pattern**: Never dump giant clip-art "THANK YOU" wordart or noisy confetti bursts.

---

## Scene-to-Mechanism Compatibility Matrix

| Scene (`zh-scene-routing.md`) | Recommended Primary Picks (Choose ≤ 1) | Avoid |
|---|---|---|
| `culture` (品牌/文化故事) | `cutout-hero`, `morph-timeline`, `zoom-carousel` | `drawer-tabs` |
| `pitch` (商业提案/发布会) | `spotlight-focus`, `cutout-hero`, `shutter-finale` | — |
| `report` (工作汇报) | `drawer-tabs`, `morph-timeline`, `iris-transition` | `zoom-carousel` |
| `academic` (学术答辩) | `morph-timeline`, `iris-transition` | `zoom-carousel`, `spotlight-focus` |
| `k12` (中小学课件) | `iris-transition`, `drawer-tabs`, `spotlight-focus` | — |
| `invest` (投资分析) | `drawer-tabs`, `morph-timeline` | `cutout-hero`, `zoom-carousel` |
| `government` (红金政务风) | `morph-timeline`, `shutter-finale` | `spotlight-focus`, `zoom-carousel` |
| `general` (通用) | `orbital-toc`, `drawer-tabs`, `iris-transition` | — |
