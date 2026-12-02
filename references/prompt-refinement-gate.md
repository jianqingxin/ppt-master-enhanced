# Interactive Prompt-Refinement Gate, One-Template Anchor & Live Watch

Mandatory pre-generation collaboration authority for PPT Master Enhanced. Its goal is to eliminate wasted tokens, mismatched styles, and stitched-template fragmentation by aligning and refining the user's intent **before** authoring slides, while keeping the entire generation process visible in a live preview window.

**Override boundary**: Only skip these blocking gates when the user explicitly instructs direct autonomous execution (e.g., `"跳过确认直接生成"` / `"don't ask, generate now"` / `"skip pilot check"`).

---

## 1. Phase 0 — Reverse Clarification & Prompt Optimization (⛔ BLOCKING)

When the user supplies a topic, rough prompt, document, screenshot, or template request, **never jump straight into image generation or SVG authoring**.

### Step 0.1 — Clarify Missing Intent in One Concise Round
Infer whatever is already clear from the user's message or attachments, propose sensible defaults, and ask only for missing high-impact decisions in **one compact round**:

1. **Goal, Audience & Pacing**: What is the core purpose, target audience, page count, and speaking duration?
2. **Visual World & Style**: What single visual mood fits best (e.g., New-Chinese Xuan-paper, clean editorial, dark tech, warm lifestyle)? Lock **one unified canvas polarity** for all body slides.
3. **Color & Typography Direction**: Primary/accent palette and display × body typeface pairing.
4. **Motion & Delivery**: Static / subtle Fade / smooth Morph / per-slide animations / speaker notes & narration video.
5. **Template & Visual Mechanism Strategy (One-Template + One-Signature-Mechanism Rule)**:
   - Does the user want free design, a reference template, or **1 optional signature visual mechanism**?
   - **Optional Sub-Skill Integration (`ppt-signature-mechanisms`)**: When the optional `ppt-signature-mechanisms` sub-skill (`skills/ppt-signature-mechanisms/`) is available, offer a lightweight opt-in toggle to pick strictly **≤ 1** curated SVG + Morph mechanism (`cutout-hero`, `orbital-toc`, `spotlight-focus`, `drawer-tabs`, `morph-timeline`, `zoom-carousel`, `iris-transition`, or `shutter-finale`) and validate/scaffold via `mechanism_kit.py`. When not installed or declined, keep zero extra context overhead.
   - **One-Template & One-Mechanism Rule**: Select **at most ONE primary template AND at most ONE signature visual gimmick/mechanism per deck** (for example, do **not** combine an orbital wheel TOC + hanging spotlight scrolls + side drawer tabs + arched silhouettes + staggered kinetic finale inside the same deck, even on a unified background). Let **one** chosen mechanism anchor the deck's visual identity while all other slides rely on restrained, airy typography and photography variations — never a showcase medley of 4–5 unrelated tricks.
   - **Active Advisory Pushback (Required)**: If a user-picked template or style clashes with the topic, audience, or content density (e.g., neon multi-photo carousel for a formal 5-minute academic/heritage report, or cluttered dark grids for an airy cultural story), **politely push back**, explain the exact mismatch, and recommend a better-fitting alternative.
6. **Dual-Mode Image Source Selection (No Vendor / Gemini Lock-In)**:
   - Run `python3 "${SKILL_DIR}/scripts/image_source.py" detect` if helpful, and offer **two first-class AI image sourcing choices** (plus `none` for pure vector / user real photos) without locking the user to Gemini or any single provider:
     - **Option A — Host Built-In Image Generator (`host-native`, zero-config)**: Directly uses the active host's native `image-generator` capability (e.g. Google Antigravity's built-in image engine; no external API key needed), with selectable quality tier: **`Pro` (高精展陈级，默认推荐)** / **`Balanced` (均衡标准级)** / **`Fast` (极速轻量级)**.
     - **Option B — External / Bring-Your-Own Image Source (Vendor-Neutral)**:
       - **B1 · Multi-Backend API (`api`)**: Dispatches through `scripts/image_gen.py` to any of the 15 supported backends (OpenAI, Google Gemini API `gemini-nano-banana-2.1`, Qwen, Zhipu GLM-Image, Volcengine Seedream, BFL FLUX, MiniMax, Stability, Ideogram, OpenRouter, SiliconFlow, fal, Replicate, etc.) based on user selection / `.env`.
       - **B2 · External Studio Prompt-Pack (`manual`)**: Exports paste-ready prompts & exact aspect ratios to `images/image_prompts.md` so the user can generate hero/consistent assets in **Google Flow (Nano Banana 2.1, 2K/4K + multi-reference consistency)**, **Midjourney**, **Jimeng**, or local **ComfyUI/Flux**, drop the files into `<project>/images/`, and verify/sync via `python3 "${SKILL_DIR}/scripts/image_source.py" sync "<project_path>"`.
     - **Option C — No AI Images (`none`)**: Pure native SVG diagrams + user-supplied real photos only.
   - Never silently switch providers or probe unconfigured third-party APIs outside the mode the user confirmed.

### Step 0.2 — Present the Refined Prompt Brief for Explicit Approval
Synthesize the user's input + confirmed preferences (including any selected template) into a clear, readable **《优化后制作指令单 / Refined Prompt Brief》**:

- **Theme & Audience Contract**: topic, target outcome, slide count, duration.
- **Locked Visual World & Single Signature Mechanism**: one unified body background color, 3–4 coordinated palette roles, title/body fonts, and **explicitly naming the single visual mechanism/motif used across the whole deck** (strictly ≤ 1 signature gimmick; no medley of multiple reference templates).
- **Template Usage Boundary** (when a template is chosen): which single template anchors the skeleton, what layout rhythm is borrowed, what visual elements are translated to match the locked palette, and confirmation that all text/images remain original.
- **Motion & Notes Plan**: transition style, animation scope, speaker notes yes/no.
- **Page-by-Page Blueprint**: 1-line headline + visual focus + concrete `Anti-pattern` per slide.

⛔ **HARD GATE**: Even after the user chooses a template, **do NOT start generating images or slides yet**. Ask: *"这份优化后的提示词与视觉方案是否符合你的预期？哪里需要调可以直接改，确认‘可以’后我就打开实时预览窗开始制作。"* Proceed **only** after explicit user approval (`可以` / `确认` / `开始吧` / `go ahead`).

---

## 2. Dual-Mode Image Generation Policy & Pre-Placement Visual Selection (⛔ BLOCKING)

When a deck requires AI-generated imagery:

1. **Record the Confirmed Image Path & Tier in the Refined Prompt Brief & `design_spec.md`**:
   - Explicitly record `AI Image Acquisition Path` as **`host-native`** (Option A), **`api`** (Option B1, with chosen backend/model), **`manual`** (Option B2, external studio prompt-pack), or **`none`**.
   - **Option A (`host-native`)**: Route through the host's native `image-generator` capability (e.g. Google Antigravity's built-in image generator) without requiring external API keys. Map the chosen tier consistently: `Pro` → high-precision editorial brief (`Model="pro"` or highest host quality), `Balanced` → standard brief (`Model="inherit"`), `Fast` → lightweight rapid pass (`Model="flash"`).
   - **Option B1 (`api`)**: Route through `python3 "${SKILL_DIR}/scripts/image_gen.py" --manifest <project>/images/image_prompts.json -o <project>/images/ [-b <backend>] [-m <model>]` using the user-selected provider among all 15 supported backends (never forcing Gemini).
   - **Option B2 (`manual` / External Studio)**: Write `<project>/images/image_prompts.json` and render `<project>/images/image_prompts.md` via `python3 "${SKILL_DIR}/scripts/image_gen.py" --render-md <project>/images/image_prompts.json`. Hand the prompt pack (with filenames & aspect ratios) to the user for generation in **Google Flow (Nano Banana 2.1)**, **Midjourney**, **Jimeng**, **ComfyUI**, etc. Once the user places files in `<project>/images/`, run `python3 "${SKILL_DIR}/scripts/image_source.py" sync "<project_path>"` to verify readiness and mark completed items `Generated`.
2. **Visual Preview & User Selection Gate (⛔ BLOCKING before SVG placement)**:
   - Regardless of whether images come from Option A (`host-native`) or Option B (`api` / `manual`), **present the candidate images visually to the user first** (labeled clearly with slide number & role) and wait for the user to **select, keep, or request regeneration/replacement** of specific images.
   - **Never** embed unreviewed generated images straight into slides without user confirmation (unless the user explicitly opted out).
   - Keep visual tone, lighting, and color temperature consistent across all selected images so they belong to the same locked visual world.

---

## 3. Chinese Copy Polish Hook (`humanizer-zh`)

Before finalizing slide headlines, body copy, and speaker notes on Chinese decks:
- If the local `humanizer-zh` skill is installed, apply its de-AI editing pass to strip hollow clichés, forced four-character parallelisms, colon-formula titles, and robotic meta-labels while preserving all verified facts (`Fact IDs`) and concise slide length.

---

## 4. Live Preview Small Window (Mandatory Before Slide 1)

Before authoring `01_*.svg`, start the live preview server and launch a compact floating browser window so the user can watch every slide appear in real time and interrupt immediately if anything looks off:

```bash
# In agent shells / Windows (run as a persistent daemon task so Job Objects do not kill the server):
python3 "${SKILL_DIR}/scripts/live_watch.py" "<project_path>" --foreground --width 1080 --height 700
# In standalone interactive terminals:
python3 "${SKILL_DIR}/scripts/live_watch.py" "<project_path>" --width 1080 --height 700
```

- Reuses `scripts/svg_editor/server.py <project_path> --live --daemon` (so all native live-reload, direct edit, and annotation capabilities remain intact).
- On Windows/macOS/Linux with Chrome or Edge installed, opens a clean chrome-less `--app=<url>` floating window; falls back seamlessly to the OS default browser if unavailable.
- Always report the live preview URL to the user immediately so they can monitor progress or stop at any time without burning remaining quota.

---

## 5. Pilot Slide Gate (2-Slide Visual Lock-In Before Full Run)

To prevent wasting time and tokens on a full 8–20 slide deck when the rendered look doesn't match the user's taste:

1. **Author Pilot Slides Only**: Generate **P01 (Cover)** + **1 representative body slide (P02 or P03)** first.
2. **Pause for Quick Visual Check** (⛔ **BLOCKING** unless the user opted out):
   - The pilot slides appear immediately in the live watch window.
   - Ask the user in 2–3 concise lines: *"封面与首张内容样板页已在实时预览窗生成，你可以直接看一下整体画风、留白、字体和色调是否满意。确认 OK 我就一口气画完剩下全部页面；想调哪里现在改成本最低。"*
3. **Full Production**: Once the user confirms the pilot look, complete all remaining slides smoothly in the exact same locked visual world, run the quality gate (`--full-output`), and export the final PPTX.
