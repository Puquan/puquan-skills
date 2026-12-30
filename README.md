# puquan-skills

**简体中文** | [English](./README.en.md)

个人维护的 AI Agent 技能仓库，共 24 个公开技能，聚焦 AI 编程时代真正的两个瓶颈：**用朴素人话拉齐人的认知与意图**（上游），以及**用可执行机检与跨模型对抗收敛持续防腐烂**（下游），让人不必逐行读代码和文档也能信任最终产品。5 个高频基础技能保留模型自动触发（model-invoked），其余 19 个专项工作流统一设置 `disable-model-invocation: true`，常驻上下文预算由 `scripts/check-skills.py` 机械强制。

仓库结构与维护约定：

- `skills/<bucket>/<name>/` 存放全部公开技能，按 [`engineering`](./skills/engineering/README.md)（9）、[`frontend`](./skills/frontend/README.md)（11）、[`productivity`](./skills/productivity/README.md)（4）三个目录分组，兼容 `npx skills add` 与本地目录软链。
- `.agents/skills/` 存放仓库自用维护技能（`sync-upstreams`、`eval-skill`），不会发布，也不会被软链到全局技能目录。
- `upstreams.json` 记录各技能的上游仓库、同步水印与本地定制约束；修改技能目录或元数据后，运行 `./scripts/check-skills.py` 校验 frontmatter、常驻与体量预算、索引一致性及相对链接，运行 `./scripts/link-skills.sh --clean` 同步软链并清理失效链接。

## 技能列表（共 24 个）

### 自动触发（Model-invoked，5 个）

在相关场景下由模型自动激活，总数与描述总字符受 `check-skills.py` 硬上限约束。

| 技能 | 分类 | 说明 | 来源 |
| :--- | :--- | :--- | :--- |
| [correct](./skills/engineering/correct/SKILL.md) | `engineering` | 将跨独立任务反复出现的同类失误固化为可维护防线，区分规则合法性与机械强制路径 | [pstack/correct](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) |
| [emil-design-eng](./skills/frontend/emil-design-eng/SKILL.md) | `frontend` | 前端 UI 工艺、微交互、缓动与时长选择及多元素编排，合并了 `choreograph` 核心规则 | [emilkowalski/skills](https://github.com/emilkowalski/skills)（`emil-design-eng` + `choreograph`） |
| [modern-web-guidance](./skills/frontend/modern-web-guidance/SKILL.md) | `frontend` | 写前端代码前先查最新的 HTML、CSS 与 Web API 规范，避免沿用过时写法 | [googlechrome/modern-web-guidance](https://github.com/googlechrome/modern-web-guidance) |
| [plain-decision](./skills/productivity/plain-decision/SKILL.md) | `productivity` | 把满是术语的技术或产品方案翻成直白话与具体后果，对比后再拍板 | 自建 |
| [writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md) | `productivity` | 面向 2026 前沿模型的 `SKILL.md`、`AGENTS.md` 与 `CLAUDE.md` 编写与裁剪准则（结构/脚本优先、自由度分级、渐进披露与实证减法） | 自建演进（综合 2026 官方指南与实证研究） |

### 显式调用（User-invoked，19 个）

均设置 `disable-model-invocation: true`，平时不进入系统提示词，按需通过命令调用。

| 命令 | 分类 | 说明 | 来源 |
| :--- | :--- | :--- | :--- |
| `/review`（[SKILL.md](./skills/engineering/review/SKILL.md)） | `engineering` | 面向代码改动、PRD、架构设计与 Skill 的跨模型对抗审查与有界 `Review → Triage → Fix → Re-Review` 收敛环路，动态探测原生多 Provider 与 Herdr（`hc`）CLI 桥接，可选复用 `~/.agents/review-defaults.md` | 自建（Herdr 桥接参考 [ninehills/skills](https://github.com/ninehills/skills)） |
| `/comment-audit`（[SKILL.md](./skills/engineering/comment-audit/SKILL.md)） | `engineering` | 诊断废话注释、敷衍的 lint/类型抑制与成片掩盖架构问题的借口注释，先出报告、经批准再清理，不顺带建强制检查 | [pstack/no-comments](https://github.com/cursor/plugins/tree/main/pstack/skills/no-comments) |
| `/test-audit`（[SKILL.md](./skills/engineering/test-audit/SKILL.md)） | `engineering` | 用「两次编辑测试」标尺诊断测试框架缺陷、金字塔倒置与低信噪比测试，先出报告、经批准再清理 | [pstack/principle-test-behavior-not-implementation](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-test-behavior-not-implementation)、[pstack/tdd](https://github.com/cursor/plugins/tree/main/pstack/skills/tdd) |
| `/no-prose`（[SKILL.md](./skills/engineering/no-prose/SKILL.md)） | `engineering` | 审计面向 Agent 的说明文档与 ADR：把可执行规则移入自动检查，保护低频运维手册与外部一手源，剩余文本按盲测消融裁剪 | [pstack/no-prose](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) |
| `/write-adr`（[SKILL.md](./skills/engineering/write-adr/SKILL.md)） | `engineering` | 撰写、替换或退役高门槛 ADR，只记录代码、类型与测试无法表达、改动成本高的架构取舍 | 自建 |
| `/setup-repo`（[SKILL.md](./skills/engineering/setup-repo/SKILL.md)） | `engineering` | 按极简能力基线初始化新旧仓库：配置可执行质量检查、CI 一致性、Issue 追踪器 CLI 检查与精简根 `AGENTS.md`，不生成冗余文档脚手架 | 自建重构 |
| `/rebuild-repo`（[SKILL.md](./skills/engineering/rebuild-repo/SKILL.md)） | `engineering` | 先审计存量仓库的测试隔离、环境一致性、CI 权限、过重自定义脚本，以及 Agent 文档与 ADR，再按减法优先分阶段重构 | 自建（编排 `setup-repo`、`correct`、`no-prose`、`write-adr`、`test-audit`、`comment-audit`） |
| `/report-skill-issue`（[SKILL.md](./skills/engineering/report-skill-issue/SKILL.md)） | `engineering` | 在任意宿主项目中收集 `puquan-skills` 真实缺陷或使用卡点，优先从架构、删减与机检角度脱敏诊断，经确认后提交到 `Puquan/puquan-skills` | 自建 |
| `/ui-polish`（[SKILL.md](./skills/frontend/ui-polish/SKILL.md)） | `frontend` | 前端打磨统一入口，区分组件与整页范围，覆盖只读体检、去 AI 味、键盘、骨架屏、首屏包体与字体，附 `compare.html` 对比页生成器 | 自建（路由至各前端专项技能） |
| `/prototype`（[SKILL.md](./skills/frontend/prototype/SKILL.md)） | `frontend` | 在仅开发环境生效的隔离路由下并行做出 3 到 5 套真实可交互 UI 方案，并提供浮层切换器与混合保留 | [emilkowalski/prototype](https://github.com/emilkowalski/skills/tree/main/skills/prototype) |
| `/pick-ui-library`（[SKILL.md](./skills/frontend/pick-ui-library/SKILL.md)） | `frontend` | 优先选用 Base UI、Sonner、cmdk、Motion、Virtuoso 等成熟前端组件库，避免手写脆弱底层组件 | [emilkowalski/pick-ui-library](https://github.com/emilkowalski/skills/tree/main/skills/pick-ui-library) |
| `/break-ui`（[SKILL.md](./skills/frontend/break-ui/SKILL.md)） | `frontend` | 给组件灌入真实极端数据，覆盖超长姓名、邮箱、RTL、emoji 与 1000 行列表，挂开发态开关并逐条报告排版破坏点 | [emilkowalski/break-ui](https://github.com/emilkowalski/skills/tree/main/skills/break-ui) |
| `/fix-layout-shift`（[SKILL.md](./skills/frontend/fix-layout-shift/SKILL.md)） | `frontend` | 在 Slow 4G 下定位并修复加载期与交互后的布局偏移（CLS），提供修复前后实测记录 | [emilkowalski/fix-layout-shift](https://github.com/emilkowalski/skills/tree/main/skills/fix-layout-shift) |
| `/mobile-native`（[SKILL.md](./skills/frontend/mobile-native/SKILL.md)） | `frontend` | 排查并修复移动端网页破绽，覆盖粘滞 hover、点击高亮、`100dvh`、输入框缩放与安全区 | [emilkowalski/mobile-native](https://github.com/emilkowalski/skills/tree/main/skills/mobile-native) |
| `/review-animations`（[SKILL.md](./skills/frontend/review-animations/SKILL.md)） | `frontend` | 按工艺标准审查动效代码，检查缓动曲线、时长、变换原点、可打断性、GPU 合成与减弱动态效果 | [emilkowalski/review-animations](https://github.com/emilkowalski/skills/tree/main/skills/review-animations) |
| `/interrupt-ui`（[SKILL.md](./skills/frontend/interrupt-ui/SKILL.md)） | `frontend` | 在动画进行到 30%/70% 时快速连点或中途打断，排查并修复跳变、重播、遮罩挡点击等问题 | [emilkowalski/interrupt-ui](https://github.com/emilkowalski/skills/tree/main/skills/interrupt-ui) |
| `/learn-taste`（[SKILL.md](./skills/frontend/learn-taste/SKILL.md)） | `frontend` | 把会话里的视觉与交互改动写入最窄且长期生效的一层：基础组件、lint 检查、局部 `AGENTS.md` 或项目级设计技能 | [emilkowalski/learn-taste](https://github.com/emilkowalski/skills/tree/main/skills/learn-taste) |
| `/shape`（[SKILL.md](./skills/productivity/shape/SKILL.md)） | `productivity` | 用最朴素的人话与交互式 `ask_user` 梳理混乱想法、陌生领域或多份参考材料，先核验原文代码契约与带日期的一手最佳实践，达成共识后自由衔接开工或落盘正式文档 | 自建 |
| `/unslop`（[SKILL.md](./skills/productivity/unslop/SKILL.md)） | `productivity` | 去除中英文文档、发布文案、技术方案与 PPTX 中的 AI 腔与排版问题，内置 `gate.py` 静态检查脚本 | [pstack/unslop](https://github.com/cursor/plugins/tree/main/pstack/skills/unslop)、[tw93/Waza `write`](https://github.com/tw93/Waza/tree/main/skills/write) |

## 安装方式

### 1. 通过 `skills` CLI 安装

适合按需安装单个或全部技能，支持 Claude Code、Cursor、OpenAI Codex、Google Antigravity、Windsurf、OpenCode 等工具：

```bash
# 交互选择或全量安装
npx skills@latest add Puquan/puquan-skills

# 仅安装单个技能（例如 shape、review 或 unslop）
npx skills@latest add Puquan/puquan-skills --skill review
```

### 2. 本地克隆并软链

适合持续维护或本地修改。运行软链脚本后，全部公开技能默认软链至 `~/.agents/skills`、`~/.claude/skills` 与 `~/.gemini/config/skills`，覆盖 Pi、Codex、Cursor、OpenCode、Claude Code 与 Google Antigravity，本地编辑或 `git pull` 即时生效：

```bash
git clone https://github.com/Puquan/puquan-skills.git
cd puquan-skills
./scripts/link-skills.sh --clean
```

`--clean` 会同时清理已退役技能或失效外部软链；如需指定其他目录，可传入 `--dest <dir>`（可重复指定）。

## 调用方式

- Claude Code / Cursor / Google Antigravity / VS Code Copilot：`/skill-name`，如 `/shape`、`/review`、`/ui-polish`
- Pi：`/skill:skill-name`
- OpenAI Codex：`$skill-name`

## 维护与上游同步

不要对 `~/.agents/skills` 直接执行 `npx skills update`：盲覆盖会洗掉本地的 `disable-model-invocation` 配置、描述裁剪与多源综合逻辑。

在仓库内维护时，直接调用仓库自用技能 `/sync-upstreams`（位于 `.agents/skills/sync-upstreams/`），或运行维护脚本：

```bash
# 1. 扫描上游仓库变更与新增技能
python3 scripts/check-upstreams.py

# 2. 查看单个技能精确到关注路径的上游 commit 与 diff
python3 scripts/check-upstreams.py --diff prototype

# 3. 移植后更新已同步的 commit，或记录有意跳过的原因
python3 scripts/check-upstreams.py --bump prototype
python3 scripts/check-upstreams.py --skip prototype --reason "Branding-only upstream edit"

# 4. 校验技能元数据、预算红线、双语 README 一致性与测试套件
python3 scripts/check-skills.py
python3 -m unittest discover -s scripts -p 'test_*.py'
```

## 上游致谢与许可

本仓库的技能基于以下开源项目修改或综合而来：

- **[Emil Kowalski: `emilkowalski/skills`](https://github.com/emilkowalski/skills)**（MIT）：设计工程工艺、动效物理规范、`prototype` 切换器、`break-ui`、`fix-layout-shift`、`mobile-native` 与 `pick-ui-library`。
- **[Lauren Tan (`@poteto`) & Cursor: `cursor/plugins` (`pstack`)](https://github.com/cursor/plugins/tree/main/pstack)**（MIT）：`unslop` 规则密度、`no-comments`、`no-prose` 消融审计、`correct` 防线固化、跨模型实证红队与行为测试标尺。
- **[Tw93: `tw93/Waza`](https://github.com/tw93/Waza)**（MIT）：中英文写作立场（`Voice > Rules`、`Material Gate`）与确定性中英文标点排版校验。
- **[Google Chrome: `modern-web-guidance`](https://github.com/googlechrome/modern-web-guidance)**（Apache-2.0）：现代 HTML、CSS 与 Web API 最佳实践。
- **[Ninehills: `ninehills/skills`](https://github.com/ninehills/skills)**（MIT）：Herdr（`hc`）持久交互终端多 CLI 编排与反漂移收敛思路。

许可证：[MIT](./LICENSE)
