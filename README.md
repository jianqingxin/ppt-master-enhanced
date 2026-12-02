# PPT Master 增强版 · 专为 Google Antigravity 优化

**让 AI 做的 PPT 不再一股 AI 味。**  
专为 **Google Antigravity（谷歌反重力）** 深度调优的原生可编辑 `.pptx` 生成 Skill —— 先确认再动笔、先挑图再进画布、悬浮小窗实时盯盘，2 页定妆后再批量成稿。

[![Google Antigravity](https://img.shields.io/badge/Optimized%20for-Google%20Antigravity-4285F4?style=flat-square&logo=google)](https://github.com/jianqingxin/ppt-master-enhanced)
[![Output](https://img.shields.io/badge/Output-Editable%20PPTX%20%2B%20SVG-D24726?style=flat-square)](#)
[![Upstream](https://img.shields.io/badge/Based%20on-ppt--master%20v6.9.0-4F7B82?style=flat-square)](https://github.com/hugohe3/ppt-master)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

**简体中文** | [English](README_EN.md)

---

![普通 AI 模板 vs PPT Master 增强版对比](docs/images/before-after-comparison.jpg)

> 同一个主题（「非遗 · 青年行动三件事」）：左侧是 AI 最爱画的齐平三卡片 + 大面积死白；右侧是增强版生成的**去框错落排版 + 宋瓷金丝开片细线**，且导出为 100% 原生可编辑的 PowerPoint 文件。

---

## 整套成稿实拍 ·「骨异而神一」

每页构图骨架不重复，但全篇锁死同一套底色、色温、字体与视觉母题，告别“东拼西凑的模板感”：

![整套成稿节选](docs/images/showcase-gallery.jpg)

---

## 为什么专为 Google Antigravity 做这版增强？

| 痛点场景 | 普通 AI / 默认工作流 | PPT Master 增强版（Antigravity 优化） |
|---|---|---|
| **需求模糊就开画** | 闷头生成 15 页，跑偏了全作废 | **先反问对齐偏好 → 出《优化后制作指令单》→ 你说“可以”再动手** |
| **一股 AI 模板味** | 齐平三卡片、彩色竖条框、八股文腔 | **去 AI 味排印 + 中文 8 场景互斥路由 + 自动联动 `humanizer-zh` 润色** |
| **配图锁死 / 盲目塞图** | 强制绑定单一厂商，或烂图直接塞进页 | **双模式配图（不绑定 Gemini）**：**① 宿主内置生图**零配置直出（Pro/Balanced/Fast）；**② 外部自选通道**（15 家 API 后端或导出提示词去 Google Flow 香蕉 2.1 / Midjourney / 即梦出图后 `image_source.py sync` 同步）；全路径先挑图再入画布 |
| **黑盒盲等** | 跑完才知道画风不对，白烧额度 | **本地悬浮预览小窗（Windows `--foreground` 稳定常驻）+ 2 页样板定妆（Pilot Gate），满意再出余页** |
| **改模板字怕撑爆框** | 手改 XML 易错位、留一堆占位符 | **`slot_editor.py` 一键列大纲、`--dry-run` 溢出预演、自动扫出未改占位残留** |
| **长流程撑爆上下文** | 报错 JSON 刷屏导致 Agent 失忆 | **`--full-output` 落盘完整报告，终端只留精简摘要 + 单页 2 轮止损预算** |

---

## 30 秒安装到 Google Antigravity

### 方式一：通过 `skills` CLI 按需安装（推荐）

```bash
# 默认安装清爽主力版（仅 ppt-master，零多余负担）
npx skills add jianqingxin/ppt-master-enhanced

# 可选加装「视觉机关 & Morph 动效」子 Skill
npx skills add jianqingxin/ppt-master-enhanced --full-depth --skill ppt-signature-mechanisms

# 一次安装全部（主 Skill + 可选视觉机关子 Skill）
npx skills add jianqingxin/ppt-master-enhanced --full-depth
```

### 方式二：手动放入 Antigravity Skill 目录

```bash
# 安装到当前工作区（Antigravity 自动识别）
git clone https://github.com/jianqingxin/ppt-master-enhanced.git .agents/skills/ppt-master

# 或安装为全局 Skill（Windows PowerShell）
git clone https://github.com/jianqingxin/ppt-master-enhanced.git "$HOME\.gemini\config\skills\ppt-master"
```

安装依赖（仅需 Python 3.10+）：

```bash
pip install -r .agents/skills/ppt-master/requirements.txt
```

### 怎么用？

在 Antigravity 对话框里直接说出你的主题即可，例如：

> 「用 ppt-master 帮我做一份 10 页《雨过天青 · 汝瓷》文化汇报 PPT，5 分钟演讲用」

Agent 会自动进入 **反问对齐 → 输出指令单确认 → 选图确认 → 悬浮小窗 2 页定妆 → 全套导出 `.pptx`** 的可控共创流程。

> 同样兼容遵循 Agent Skills 规范的 Claude Code、Codex 等客户端；在 Google Antigravity 中可获得内置生图、悬浮小窗与本地 `humanizer-zh` 联动的完整体验。

---

## 可选装子 Skill：`ppt-signature-mechanisms`（8 套原生 SVG + Morph 视觉机关）

日常做汇报追求清爽克制，不需要一直背着大段花哨动效规范；因此我们将高阶模板视觉技巧独立拆分为**可选装子 Skill**（`skills/ppt-signature-mechanisms/`），平时零上下文负担，需要出彩时按需启用：

- **严格单机关铁律**：每套 PPT 最多启用 **1 个**主力视觉机关（脚本 `validate-selection` 强制拦截混搭），其余页面保持开阔呼吸排版，绝不拼凑“花活大杂烩”。
- **100% 原创开源合规**：不含任何第三方商业 `.pptx` 模板，全部抽象为原生 SVG 几何配方 + PowerPoint 平滑切换（`!!` 同名 Morph）参数，并自动翻译成主流程锁定的底色与字体系。

| ID | 视觉机关 | 适用页 / 场景 |
|---|---|---|
| `cutout-hero` | 镂空遮罩开场封面 | 品牌/文化/发布会封面定调 |
| `orbital-toc` | 旋转轨道 / 弧形转盘目录 | 3–5 章节目录与过场（Morph） |
| `spotlight-focus` | 聚光灯焦点切换 | 发布会/课件逐项聚焦（Morph） |
| `drawer-tabs` | 侧边抽拉分栏卡 | 工作汇报/方案 3–4 要点展开（Morph） |
| `morph-timeline` | 镜头平移时间轴 | 发展历程/里程碑横移推进（Morph） |
| `zoom-carousel` | 焦点放大多图画廊 | 作品集/非遗实景多图展示（Morph） |
| `iris-transition` | 圆圈 / 几何虹膜过渡 | 章节平滑衔接过渡（Morph） |
| `shutter-finale` | 上下闭合 / 阶梯收尾 | 演讲/答辩高记忆点收尾 |

```bash
# 查看全部 8 套机关 / 按场景推荐 / 生成单机关锁定蓝图
python3 skills/ppt-signature-mechanisms/scripts/mechanism_kit.py list
python3 skills/ppt-signature-mechanisms/scripts/mechanism_kit.py recommend --scene culture
python3 skills/ppt-signature-mechanisms/scripts/mechanism_kit.py scaffold orbital-toc --palette-bg "#F6F4EF" --palette-accent "#4F7B82"
```

---

## 核心增强模块一览

<details>
<summary><b>展开查看 6 大增强模块与脚本路径</b></summary>

1. **先反问、出指令单、单模板骨架防割裂**（`references/prompt-refinement-gate.md`）
   - 先用一轮简洁核实对齐受众/页数、风格、配色、字体、动效与是否选用模板，输出《优化后制作指令单》并等明确确认后才动手。
   - 最多锚定 1 套主模板骨架，拒绝跨页混搭拼凑；若模板与主题明显不搭，主动劝退并给替代方案。
2. **双模式配图引擎（不强制绑定 Gemini）+ 选图门禁 + `humanizer-zh` 联动**（`scripts/image_source.py`、`references/prompt-refinement-gate.md`）
   - **选项 A · 宿主内置生图（`host-native`）**：零 API Key 直调宿主内置生图能力（如 Google Antigravity 内置生图），支持 **Pro / Balanced / Fast** 三档质量策略。
   - **选项 B · 外部自选通道（完全解耦，不锁厂商）**：支持 `scripts/image_gen.py` 的 15 家 API 后端（OpenAI、Google API `gemini-nano-banana-2.1`、通义 Qwen、智谱 GLM、火山 Seedream、FLUX、OpenRouter 等），或导出 `images/image_prompts.md` 提示词工单到 **Google Flow（Nano Banana 2.1，2K/4K + 参考图锁风格）** / **Midjourney** / **即梦** / **ComfyUI** 出图，丢进 `images/` 后执行 `image_source.py sync` 自动验收；也可选择纯矢量/实拍不生图。
   - 无论哪种模式，配图均先预览挑选（保留/重画/替换）再入画布；本机装有 `humanizer-zh` 时自动给中文标题、正文和口播稿去 AI 腔。
3. **实时悬浮预览小窗 + 2 页样板定妆**（`scripts/live_watch.py`）
   - 第 1 页绘制前自动拉起无多余标签栏的本地悬浮小窗（Chrome/Edge `--app` 模式 + Windows `--foreground` 常驻），边画边看随时叫停。
   - 先出「封面 + 第 1 张代表正文页」定妆，确认画风与留白后再批量完成余页。
4. **中文 8 场景互斥路由 + 去 AI 味排印 +「骨异而神一」**（`references/zh-scene-routing.md`）
   - 覆盖通用、工作汇报、学术答辩、中小学课件、投资分析、红金政务、品牌/文化故事、商业提案 8 大中文高频场景。
   - 禁用“浅底圆角框 + 左侧彩色竖条”、齐平三卡片、页页同款顶部横线、四字对仗八股与 `核心判断：` 等机械标签。
5. **模板文本槽大纲、`--dry-run` 溢出预演与占位残留扫描**（`scripts/slot_editor.py`）
   - `outline` 按阅读顺序列出可编辑槽位与实测容量；`set-text --dry-run` 写入前测溢出并保留首 run 样式；`residue` 扫出漏改的模板占位文字。
6. **上下文防爆紧凑诊断 + 止损预算**（`scripts/svg_quality/`）
   - `--full-output <path>` 将完整 JSON 诊断写盘，终端只给摘要与最多 3 条优先项；单页最多 2 轮止损修复，杜绝死循环。

</details>

<details>
<summary><b>展开查看完整保留的原版核心能力（未修改）</b></summary>

- **原生 SVG → DrawingML/OOXML 引擎**：187 种 Office 预设形状、布尔合并、渐变/光晕/投影、艺术字及九宫格色键切图（`slice`）。
- **`Fact IDs` 事实溯源契约**：严格区分外部真实事实引用（`F001`）与示例规划假设（`Data class: scenario`）。
- **P05 早期门禁 + 每 5 页 `spec_lock.md` 重锚**：长文稿防风格漂移。
- **字节级无损 `--roundtrip` 原生 PPTX 编辑**：未改页原样 `passthrough`，保留源 `shape-id` 兼容动画与 Morph。
- **全链路多媒体交付**：演讲者备注、TTS 配音、自动换片时序、对象动画与原生 MP4 视频导出。

</details>

---

## 常用命令速查

```bash
# 1. 运行完整性守卫与升级回归单测
python3 scripts/attribution_guard.py
PYTHONPATH=scripts python3 -m unittest -v scripts/tests/test_slot_editor_and_upgrades.py

# 2. 检测当前环境可用的双模式生图通道 / 外部出图后一键同步清单
python3 scripts/image_source.py detect
python3 scripts/image_source.py sync projects/<project_name>

# 3. 启动实时悬浮预览小窗口（Windows 后台常驻加 --foreground）
python3 scripts/live_watch.py projects/<project_name> --width 1080 --height 700
python3 scripts/live_watch.py projects/<project_name> --shutdown

# 4. 文本槽大纲、干跑防溢出写入、占位残留检查
python3 scripts/slot_editor.py outline projects/<project_name>/svg_output/01_cover.svg
python3 scripts/slot_editor.py set-text projects/<project_name>/svg_output/01_cover.svg --dry-run --edits '{"cover_presenter":"汇报人：张三"}'
python3 scripts/slot_editor.py residue projects/<roundtrip_workspace>

# 5. 上下文防爆紧凑质量检查
python3 scripts/svg_quality_checker.py projects/<project_name> --quick-generate --canonical-authoring --stage final --full-output projects/<project_name>/validation/svg_quality_report.json
```

---

## 致谢与开源协议

本项目基于 MIT 协议开源项目 **[hugohe3/ppt-master](https://github.com/hugohe3/ppt-master)**（v6.9.0，Copyright © 2025-2026 Hugo He）构建，完整保留原项目版权声明、`LICENSE`、`SPONSORS.md`、`SPONSORS_CN.md`、完整性守卫（`scripts/attribution_guard.py`）以及全部核心引擎能力。

MIT License —— 详见 [LICENSE](LICENSE)（Copyright © 2025-2026 Hugo He）。
