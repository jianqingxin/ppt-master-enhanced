# Chinese Scene Routing, Quantitative Layout Floor & Repair Stop-Loss

Optional precision-enhancement reference for PPT Master. It **augments** (never replaces) PPT Master's orthogonal `mode × visual_style × consumption_mode` architecture, native SVG expression range, `Fact IDs` provenance, and round-trip preservation.

Load this reference when:
- Planning Chinese business, government, academic, K-12 education, equity research, brand, or commercial pitch decks; or
- Enforcing quantitative anti-AI-pattern layout discipline and repair stop-loss budgets during generation or template editing.

---

## 1. Eight Mutually Exclusive Scenario Routes (Chinese High-Frequency Contexts)

Resolve at most **one** scenario row when the user's domain clearly matches a specialized context; otherwise fall back to `General`. These scenarios seed recommended PPT Master `mode`, `visual_style`, and `consumption_mode` starting points without locking out custom overrides.

| Scenario | Core Tone | Applicable Context | Exclusive Boundary | Recommended PPT Master Seed (`mode` / `visual_style` / `reading`) |
|---|---|---|---|---|
| **General (Fallback)** | Purpose-driven, non-generic | Product intros, tech talks, project proposals, university lectures, corporate training | Default fallback when no specialized row matches; absorbs university & corporate training | Context-derived / `swiss-minimal` or `editorial` / `balanced` |
| **Work Report (工作汇报)** | Data-first, conclusion-first, decision-oriented | Weekly/monthly/quarterly reviews, OKR/KPI reviews, annual summaries, promotion reviews, uploaded-data reports | Operational management & accountability | `pyramid` / `swiss-minimal` or `data-journalism` / `balanced` |
| **Academic (学术风)** | Credible, evidence-driven, restrained blue/white | Thesis proposals, mid-term/defense decks, research closings, literature reviews, medical/clinical reports | Excludes K-12 teaching slides | `pyramid` or `briefing` / `swiss-minimal` / `text` or `balanced` |
| **K-12 Courseware (教学课件)** | Learner-centered, problem-driven | Primary/secondary new lessons, review classes, exercise explanations, micro-lessons | **K-12 only**; university & enterprise training route to `General` | `instructional` / `soft-rounded` or `chalkboard` / `presentation` |
| **Investment Research (投资分析)** | Rigorous, traceable evidence, transparent assumptions | Industry research, company deep dives, IC memos, broker reports, IPO roadshows, buy-side DD, valuations | Excludes generic marketing pitches; pairs strictly with `Fact IDs` | `pyramid` / `data-journalism` or `editorial` / `text` |
| **Red-Gold Government (红金政务风)** | Solemn, ceremonial, Chinese-first | Government/SOE briefings, party lessons, commendation ceremonies, policy outreach | Formal public-sector & ceremonial governance | `briefing` or `pyramid` / `editorial` (red-gold anchors) / `balanced` |
| **Brand Story (品牌故事)** | Narrative arc, generous whitespace, photography-led | Brand books, visual identity proposals, concept pitches, lifestyle/consumer storytelling | Brand identity & creative concept proposals route here, not Commercial Pitch | `narrative` / `photo-editorial` or `editorial` / `presentation` |
| **Commercial Pitch (商业提案)** | Dramatic, high-value-density, proof-driven | Sales proposals, marketing plans, BPs, fundraising roadshows, product launches | Split first into **Persuasion** (`pyramid`/`narrative`) vs **Launch/Keynote** (`showcase`) | `narrative` or `showcase` / `dark-tech` or `photo-editorial` / `presentation` |

---

## 2. Quantitative Anti-AI-Pattern Floor

Apply these measurable layout baselines unless an installed template or explicit user spec overrides them:

### 2.1 Spacing & Partitioning Hierarchy
1. **8 px Grid**: Keep all padding, gutters, and spacing on multiples of 8 px (`8 / 16 / 24 / 32 / 48 / 56`).
2. **Strict Three-Tier Spacing Inequality**:
   ```text
   paragraph_gap < intra_zone_title_gap (T) < inter_zone_gap (G)
   ```
   - Body line height `1.4–1.6`, card title `1.2–1.35`, slide title `1.1–1.25` (hard floor `1.2`).
   - Paragraph gap `= font_size × 0.5–1.0` and strictly greater than intra-line leading.
   - Flattening any adjacent tier destroys visual hierarchy and must be fixed.
3. **Partitioning Priority**:
   - **Default**: Whitespace + shared alignment edges (for gaps `< 32 px`).
   - **Second**: Full-measure `1 px` neutral hairline rule (for gaps `≥ 32 px`; budget **≤ 3 horizontal rules per slide**).
   - **Last resort**: Subtle tinted container surface (only for real semantic grouping/status; **≤ 3 cards/blocks per slide**).
   - **Forbidden**: Short decorative color bars/ticks beside every heading, or repeating equal-width 3-card grids on consecutive slides.
4. **Motif Discipline**: One cross-page structural motif belongs on the primary frame/header only—never duplicated inside every card subheading.

### 2.2 Density, Whitespace & Anchor Numbers
- **Data Requires Judgment**: Every key metric must be followed by a concise takeaway (`what it means` / `decision impact` / `next action`)—raw numbers alone are dashboards, not presentations.
- **Hero Number Discipline**: Oversized numerals (`≥ 72 px`) occupy their own line with `≥ 40 px` breathing clearance; units and qualifiers sit bottom-right aligned, never squeezed inline with multi-line prose inside a narrow box.
- **No Hollow Containers**: Containers hug their content (`≥ 85%` planned fill). If a content slide leaves `> 60 px` unintended empty void at the bottom, either vertically center the body block or expand inter-zone gaps while keeping the title band locked.
- **Rhythm & Asymmetry**: Avoid identical layouts on adjacent pages; never run 3 consecutive symmetric card-grid pages; Hero slides prohibit uniform equal-width card rows.

### 2.3 Per-Page Explicit `Anti-pattern` Field
In `design_spec.md §IX` (or transient Quick briefs), attach a concrete page-specific `Anti-pattern` line rather than vague advice like "avoid AI look":
- *Hero metric slide*: `Anti-pattern: no equal-width 3-card row; do not bury the headline figure inside a chart legend corner.`
- *Section divider*: `Anti-pattern: no 4-card preview grid; no multi-sentence body paragraphs.`
- *Comparison slide*: `Anti-pattern: no stacked identical bullets without a visual contrast axis or difference callout.`

---

## 3. Repair Stop-Loss Budget & Defect-Driven Review

Prevent endless pixel-tweaking loops and token burn during quality checks and template edits:

1. **Per-Slide Retry Cap (Max 2 Rounds)**: If the same layout/overflow defect on a slide survives **2 consecutive local repair passes**, stop local coordinate/font-size tweaking immediately. Escalate to structural action: condense copy, split the slide, or swap to a better-fitting template source slide.
2. **Defect-Driven Review Only**: During final verification or round-trip repair, fix **objective defects only**—overflow, overlap, illegibility, broken order, `template-text-residue` placeholders, or factual/data inconsistency. Once a slide is readable, accurate, and error-free, do **not** run cosmetic whitespace or wording polish loops.
3. **Batch Execution for Template Reuse**: Edit, dry-run check, and validate template-reused slides in batches of **3–5 pages** instead of round-tripping the model after every single slide.
4. **Context-Safe Diagnostics**: When `svg_quality_checker.py` output is large, pass `--full-output <path>` so full JSON diagnostics go to disk and stdout prints at most 3 previews plus the summary.
5. **User-Facing Terminology Firewall**: Keep internal tooling terms (`SlideDSL`, `authoring-svg-flat`, `0-based index`, CLI flags, JSON schema names) out of routine user progress updates. Speak in natural user language (e.g., 内容大纲 / 风格设计 / 第 3 页 / 页面检查 / 导出交付), surfacing technical details only when diagnosing an actionable blocker or when the user asks.
