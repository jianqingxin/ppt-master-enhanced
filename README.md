# PPT Master 增强版（`ppt-master-enhanced`）

**简体中文** | [English](README_EN.md)

> 基于 MIT 协议开源项目 [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master)（v6.9.0，Copyright © 2025-2026 Hugo He）构建的增强版本。完整保留原项目版权声明、`LICENSE`、`SPONSORS.md`、`SPONSORS_CN.md`、完整性守卫（`scripts/attribution_guard.py`）以及全部核心领先能力。

---

## 核心升级亮点（v3 交互共创增强）

### 1. 先反问、先优化提示词、确认后再生成（`references/prompt-refinement-gate.md`）
- **绝不闷头瞎画**：收到模糊需求后不直接生图或写页，而是先用一轮简洁核实对齐 **目标受众/页数时长、整体风格、主底色与配色、字体组合、动效选择、是否选用模板**。
- **输出《优化后制作指令单》**：整合你的原始想法、补充偏好与选定模板，形成结构清晰的蓝图；**即便选定了模板，也必须等你明确确认“可以”后才动手**。
- **单模板骨架防割裂 & 主动把关**：一般只锚定 **1 套** 最贴合的主模板，只借其骨架与节奏，绝不拼凑多套异质模板导致跨页割裂；若所选模板与主题明显不搭，Agent 会主动提出反对建议与替代方案；文案与图片始终 100% 原创。

### 2. 生图模型与等级可选（默认 Gemini 4 Argon）+ 选图预览门禁 + 中文文案去 AI 润色（`references/prompt-refinement-gate.md`）
- **生图模型 & 质量等级可选**：前置确认阶段可直接选择生图模型（默认推荐宿主内置 **Gemini 4 Argon**，也可按需切换指定模型或不生图，绝不私自乱找第三方 API）及生图等级（**Pro 高精展陈级 / Balanced 均衡标准级 / Fast 极速轻量级**）。
- **先看图挑选，再进画布**：所有生成的配图先直接发给用户预览与挑选确认（保留/重画/微调），确认后再嵌入幻灯片，杜绝盲目塞图。
- **中文润色联动**：检测到本机已安装 `humanizer-zh` 时，自动对中文标题、正文与口播稿过一遍去 AI 腔润色。

### 3. 实时监控悬浮小窗口 + 2 页样板定妆门禁（`scripts/live_watch.py`）
- **全程透明可见**：在绘制第 1 页之前自动启动本地实时预览服务，并在本机弹出紧凑无多余标签栏的悬浮预览小窗（Chrome/Edge `--app` 模式，自动回退默认浏览器），边生成边实时查看，不满意随时叫停。
- **2 页样板定妆（Pilot Slide Gate）**：先出 **封面 + 第 1 张代表性正文页** 让你在实时小窗确认画风、留白、字体与色调，满意后再批量完成剩余页面，彻底避免一次性烧完时间与额度。

### 4. 去 AI 味排印、打破单调线条与「骨异而神一」（`references/zh-scene-routing.md`）
- **中文高频 8 场景互斥路由**：精准区分通用、工作汇报、学术答辩、中小学教学课件、投资分析、红金政务风、品牌/文化故事、商业提案（说服型/发布型）。
- **告别 AI 模板腔与整齐线条**：禁止页页复制同款顶部全宽横线、禁止“浅底圆角框 + 左侧彩色竖条”、禁止齐平三卡片与四字对仗八股、禁止 `核心判断：` / `立刻能做：` 等机械标签。
- **跨页视觉统一（骨异而神一）**：每页构图骨架可以灵活变化，但全篇锁定同一套主底色极性、色温、字体与母题系统，拒绝深浅乱跳与拼贴割裂。

### 5. 模板文本槽大纲、`--dry-run` 安全改写与占位残留检测（`scripts/slot_editor.py`）
- **`outline`**：无需通读数千行 SVG XML，按阅读顺序列出所有可编辑文本槽（序号 `#`、`id`/选择器、行号、逻辑栏分组、`[DUPLICATE]` 重复标记、实测容量余量）。
- **`set-text --dry-run` / `set-text`**：写入前先测算水平/垂直溢出；保留首 run 排版样式并清理残余 `<tspan>`；支持传 `null` 删框；对缺失/重复/只读 Master-Layout/原子 Proxy 槽位 fail-closed 报错保护。
- **`residue`**：自动检测已编辑页面中仍与原模板一字不差的占位文字（`template-text-residue` 警告），区分固定页脚/年份与疑似漏改占位符。

### 6. 基线豁免计数 & 上下文防爆紧凑诊断（`scripts/svg_quality/`）
- Round-trip 校验自动记录 `baselined_exempt_count` 并输出非阻塞 `template-text-residue` 告警。
- 新增 `--full-output <path>` 参数：完整 JSON 诊断写入磁盘，终端仅输出规模摘要与最多 3 条优先预览，避免大报错撑爆上下文窗口。
- 内置单页最多 2 轮止损修复预算与缺陷驱动复核，防止无限微调循环。

---

## 完整保留的原生领先能力（未修改）

- **原生 SVG → DrawingML/OOXML 渲染引擎**：187 种 Office 预设形状、布尔合并、渐变/光晕/投影、艺术字及九宫格色键切图（`slice`）。
- **`Fact IDs` 事实溯源契约**：严格区分外部真实事实引用（`F001`）与示例规划假设（`Data class: scenario`）。
- **P05 早期门禁（Early Gate）+ 每 5 页 `spec_lock.md` 重锚**：长文稿防风格漂移与系统性排版偏差。
- **字节级无损 `--roundtrip` 原生 PPTX 编辑**：未改页原样 `passthrough` 还原、保留源 `shape-id` 兼容动画与 Morph、不支持对象以原子 Proxy 无损保留。
- **全链路多媒体交付**：演讲者备注、TTS 配音、自动换片时序、对象动画与原生 MP4 视频导出。

---

## 常用命令速查

```bash
# 1. 运行完整性守卫与升级回归单测
python3 scripts/attribution_guard.py
PYTHONPATH=scripts python3 -m unittest -v scripts/tests/test_slot_editor_and_upgrades.py

# 2. 启动实时悬浮预览小窗口（生成第 1 页前运行）
python3 scripts/live_watch.py projects/<project_name> --width 1080 --height 700
python3 scripts/live_watch.py projects/<project_name> --shutdown

# 3. 模板/页面文本槽大纲、干跑防溢出与精准写入
python3 scripts/slot_editor.py outline projects/<project_name>/svg_output/01_cover.svg
python3 scripts/slot_editor.py set-text projects/<project_name>/svg_output/01_cover.svg --dry-run --edits '{"cover_presenter":"汇报人：张三"}'
python3 scripts/slot_editor.py residue projects/<roundtrip_workspace>

# 4. 上下文防爆紧凑质量检查
python3 scripts/svg_quality_checker.py projects/<project_name> --quick-generate --canonical-authoring --stage final --full-output projects/<project_name>/validation/svg_quality_report.json
```

---

## 开源协议

MIT License —— 详见 [LICENSE](LICENSE)（Copyright © 2025-2026 Hugo He）。
