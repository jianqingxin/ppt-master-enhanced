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
   - Does the user want free design or a reference template?
   - **One-Template & One-Mechanism Rule**: Select **at most ONE primary template AND at most ONE signature visual gimmick/mechanism per deck** (for example, do **not** combine an orbital wheel TOC + hanging spotlight scrolls + side drawer tabs + arched silhouettes + staggered kinetic finale inside the same deck, even on a unified background). Let **one** chosen mechanism anchor the deck's visual identity while all other slides rely on restrained, airy typography and photography variations — never a showcase medley of 4–5 unrelated tricks.
   - **Active Advisory Pushback (Required)**: If a user-picked template or style clashes with the topic, audience, or content density (e.g., neon multi-photo carousel for a formal 5-minute academic/heritage report, or cluttered dark grids for an airy cultural story), **politely push back**, explain the exact mismatch, and recommend a better-fitting alternative.
6. **Image Model & Quality Tier Selection**:
   - **Image model**: default to **`Gemini 4 Argon`** (host-native `image-generator`), while allowing the user to explicitly pick an alternate configured model or `No AI images` (real user photos / pure vector only). Never hunt for third-party image APIs unless the user explicitly selects one.
   - **Quality / speed tier**: offer a clear tier choice before generating — **`Pro` (高精展陈级，默认推荐，细节与光影最优)** / **`Balanced` (均衡标准级，速度与画质平衡)** / **`Fast` (极速轻量级，快速出图省额度)** — and map the chosen tier to both prompt craft and subagent execution model (`pro` / `inherit` / `flash`).

### Step 0.2 — Present the Refined Prompt Brief for Explicit Approval
Synthesize the user's input + confirmed preferences (including any selected template) into a clear, readable **《优化后制作指令单 / Refined Prompt Brief》**:

- **Theme & Audience Contract**: topic, target outcome, slide count, duration.
- **Locked Visual World & Single Signature Mechanism**: one unified body background color, 3–4 coordinated palette roles, title/body fonts, and **explicitly naming the single visual mechanism/motif used across the whole deck** (strictly ≤ 1 signature gimmick; no medley of multiple reference templates).
- **Template Usage Boundary** (when a template is chosen): which single template anchors the skeleton, what layout rhythm is borrowed, what visual elements are translated to match the locked palette, and confirmation that all text/images remain original.
- **Motion & Notes Plan**: transition style, animation scope, speaker notes yes/no.
- **Page-by-Page Blueprint**: 1-line headline + visual focus + concrete `Anti-pattern` per slide.

⛔ **HARD GATE**: Even after the user chooses a template, **do NOT start generating images or slides yet**. Ask: *"这份优化后的提示词与视觉方案是否符合你的预期？哪里需要调可以直接改，确认‘可以’后我就打开实时预览窗开始制作。"* Proceed **only** after explicit user approval (`可以` / `确认` / `开始吧` / `go ahead`).

---

## 2. Image Generation Policy & Pre-Placement Visual Selection (⛔ BLOCKING)

When a deck requires AI-generated imagery:

1. **Selectable Image Engine & Quality Tier (Default: `Gemini 4 Argon` + `Pro`)**:
   - Present the image model (`Gemini 4 Argon` [default], user-specified alternative, or `none`) and quality tier (`Pro` / `Balanced` / `Fast`) during Phase 0 clarification and record both in the Refined Prompt Brief.
   - When `Gemini 4 Argon` is active (default), route exclusively through the host's native `image-generator` capability; **never** search for, probe, or silently switch to third-party image APIs or external models (`DALL-E`, `Flux`, `Midjourney`, etc.) unless the user explicitly chooses one.
   - Map the user's chosen tier consistently: `Pro` → high-precision editorial brief (`Model="pro"` or highest host quality), `Balanced` → standard brief (`Model="inherit"`), `Fast` → lightweight rapid pass (`Model="flash"`).
2. **Visual Preview & User Selection Gate (⛔ BLOCKING before SVG placement)**:
   - Immediately after generating candidate images, **present them visually to the user first** (e.g., via an embedded preview gallery/artifact or direct image display, labeled clearly with slide number & role) and wait for the user to **select, keep, or request regeneration** of specific images.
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
