# puquan-skills

**简体中文** | [English](./README.en.md)

个人维护的 AI Agent 技能仓库，覆盖软件工程、前端 UI 工艺与清晰写作，共 31 个公开技能。仓库聚焦两件事：防止代码与文档腐化，并控制常驻上下文预算。9 个高频基础技能保留模型自动触发（model-invoked），其余 22 个专项工作流统一设置 `disable-model-invocation: true`，平时不占上下文，按需显式调用。

仓库结构与维护约定：

- `skills/<bucket>/<name>/` 存放全部公开技能，按 [`engineering`](./skills/engineering/README.md)（16）、[`frontend`](./skills/frontend/README.md)（11）、[`productivity`](./skills/productivity/README.md)（4）三个目录分组，兼容 `npx skills add` 与本地目录软链。
- `.agents/skills/` 存放仓库自用维护技能（`sync-upstreams`、`eval-skill`），不会发布，也不会被软链到全局技能目录。
- `upstreams.json` 记录各技能的上游仓库、同步水印与本地定制约束；修改技能目录或元数据后，运行 `./scripts/check-skills.py` 校验 frontmatter、索引一致性与相对链接，运行 `./scripts/link-skills.sh --clean` 同步软链并清理失效链接。

## 技能列表（共 31 个）

### 自动触发（Model-invoked，9 个）

在相关场景下由模型自动激活，描述均已精简以控制常驻 token 占用。

| 技能 | 分类 | 说明 | 来源 |
| :--- | :--- | :--- | :--- |
| [code-review](./skills/engineering/code-review/SKILL.md) | `engineering` | 并行多轴 diff 审查（规范 + 需求 + 改动测试或业务行为时按需拉起独立测试验证轴），带范围污染熔断、无计划豁免原则、接缝/生命周期检查与文档/计划退役核查 | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/code-review)、[ce-code-review](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-code-review) |
| [codebase-design](./skills/engineering/codebase-design/SKILL.md) | `engineering` | 深模块（deep module）设计词表，用于划分模块边界、设计接缝与提升 AI 可读性 | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/codebase-design) |
| [correct](./skills/engineering/correct/SKILL.md) | `engineering` | 将跨独立任务反复出现的同类失误固化为可维护防线，区分规则合法性与机械强制路径 | [pstack/correct](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) |
| [diagnosing-bugs](./skills/engineering/diagnosing-bugs/SKILL.md) | `engineering` | 面向疑难缺陷与性能退化的复现、假设排除与根因定位流程 | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/diagnosing-bugs) |
| [pr](./skills/engineering/pr/SKILL.md) | `engineering` | 自动识别仓库的托管平台 CLI，按改动内容生成结构化 Pull Request 说明 | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/pr) |
| [emil-design-eng](./skills/frontend/emil-design-eng/SKILL.md) | `frontend` | 前端 UI 工艺、微交互、缓动与时长选择及多元素编排，合并了 `choreograph` 核心规则 | [emilkowalski/skills](https://github.com/emilkowalski/skills)（`emil-design-eng` + `choreograph`） |
| [modern-web-guidance](./skills/frontend/modern-web-guidance/SKILL.md) | `frontend` | 写前端代码前先查最新的 HTML、CSS 与 Web API 规范，避免沿用过时写法 | [googlechrome/modern-web-guidance](https://github.com/googlechrome/modern-web-guidance) |
| [plain-decision](./skills/productivity/plain-decision/SKILL.md) | `productivity` | 把满是术语的技术或产品方案翻成直白话与具体后果，对比后再拍板 | 自建 |
| [writing-for-agents](./skills/productivity/writing-for-agents/SKILL.md) | `productivity` | 编写可预测的 `SKILL.md`、`AGENTS.md` 与 `CLAUDE.md` 文档的原则与规范 | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) |

### 显式调用（User-invoked，22 个）

均设置 `disable-model-invocation: true`，平时不进入系统提示词，按需通过命令调用。

| 命令 | 分类 | 说明 | 来源 |
| :--- | :--- | :--- | :--- |
| `/comment-audit`（[SKILL.md](./skills/engineering/comment-audit/SKILL.md)） | `engineering` | 诊断废话注释、敷衍的 lint/类型抑制与成片掩盖架构问题的借口注释，先出报告、经批准再清理，不顺带建强制检查 | [Matt Pocock](https://x.com/mattpocockuk/status/2123798388227403983)、[pstack/no-comments](https://github.com/cursor/plugins/tree/main/pstack/skills/no-comments) |
| `/test-audit`（[SKILL.md](./skills/engineering/test-audit/SKILL.md)） | `engineering` | 用「两次编辑测试」标尺诊断测试框架缺陷、金字塔倒置与低信噪比测试，先出报告、经批准再清理 | [pstack/principle-test-behavior-not-implementation](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-test-behavior-not-implementation)、[pstack/tdd](https://github.com/cursor/plugins/tree/main/pstack/skills/tdd) |
| `/no-prose`（[SKILL.md](./skills/engineering/no-prose/SKILL.md)） | `engineering` | 审计面向 Agent 的说明文档与 ADR：把可执行规则移入自动检查，保护低频运维手册与外部一手源，剩余文本按盲测消融裁剪 | [pstack/no-prose](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) |
| `/write-adr`（[SKILL.md](./skills/engineering/write-adr/SKILL.md)） | `engineering` | 撰写、替换或退役高门槛 ADR，只记录代码、类型与测试无法表达、改动成本高的架构取舍 | 自建 |
| `/puquan-plan`（[SKILL.md](./skills/engineering/puquan-plan/SKILL.md)） | `engineering` | 按任务规模分三档做技术规划：聊天简报、双方案草图，或带 PR 分组、接缝契约与硬停止条件的临时 `docs/plans/*.md`，可直接衔接 `/shape` 产出的需求契约 | 自建综合（早期参考 [ce-plan](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-plan)、[pstack/architect](https://github.com/cursor/plugins/tree/main/pstack/skills/architect)、`to-spec`） |
| `/to-tickets`（[SKILL.md](./skills/engineering/to-tickets/SKILL.md)） | `engineering` | 将规划中可独立合并的 PR 分组拆分为可直接独立开工的 Issue，补齐计划锚点、接缝契约、实证验收标准与阻塞关系 | [mattpocock/to-tickets](https://github.com/mattpocock/skills/tree/main/skills/engineering/to-tickets) |
| `/puquan-work`（[SKILL.md](./skills/engineering/puquan-work/SKILL.md)） | `engineering` | 端到端执行单个或多个 Issue、`docs/plans/*.md` 或聊天简报：启动时一次锁定内联、并行或 Herdr worktree 模式，带硬停止条件、跨接缝检查、`code-review` 与计划退役 | 自建综合（早期参考 [mattpocock/implement-spec](https://github.com/mattpocock/skills/tree/main/skills/engineering/implement-spec)、`implement`、[ce-work](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-work)、`tdd`） |
| `/interrogate`（[SKILL.md](./skills/engineering/interrogate/SKILL.md)） | `engineering` | 面向代码改动、方案与大型架构的并行红队质询，只报带代码或实证依据的缺陷，支持自适应多模型评审 | [pstack/interrogate](https://github.com/cursor/plugins/tree/main/pstack/skills/interrogate)、`arena`、`in-your-own-words` |
| `/setup-repo`（[SKILL.md](./skills/engineering/setup-repo/SKILL.md)） | `engineering` | 按极简能力基线初始化新旧仓库：配置可执行质量检查、CI 一致性、Issue 追踪器 CLI 检查与精简根 `AGENTS.md`，不生成冗余文档脚手架 | 自建重构（早期源自 [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/engineering/setup-matt-pocock-skills)） |
| `/rebuild-repo`（[SKILL.md](./skills/engineering/rebuild-repo/SKILL.md)） | `engineering` | 先审计存量仓库的测试隔离、环境一致性、CI 权限、过重自定义脚本，以及 Agent 文档与 ADR，再按减法优先分阶段重构 | 自建（编排 `setup-repo`、`correct`、`no-prose`、`write-adr`、`codebase-design`、`test-audit`、`comment-audit`） |
| `/report-skill-issue`（[SKILL.md](./skills/engineering/report-skill-issue/SKILL.md)） | `engineering` | 在任意宿主项目中收集 `puquan-skills` 真实缺陷或使用卡点，脱敏并对照仓库原则整理，经确认后提交到 `Puquan/puquan-skills` | 自建 |
| `/ui-polish`（[SKILL.md](./skills/frontend/ui-polish/SKILL.md)） | `frontend` | 前端打磨统一入口，区分组件与整页范围，覆盖只读体检、去 AI 味、键盘、骨架屏、首屏包体与字体，附 `compare.html` 对比页生成器 | 自建（路由至各前端专项技能） |
| `/prototype`（[SKILL.md](./skills/frontend/prototype/SKILL.md)） | `frontend` | 在仅开发环境生效的隔离路由下并行做出 3 到 5 套真实可交互 UI 方案，并提供浮层切换器与混合保留 | [emilkowalski/prototype](https://github.com/emilkowalski/skills/tree/main/skills/prototype)、[mattpocock/prototype](https://github.com/mattpocock/skills/tree/main/skills/engineering/prototype) |
| `/pick-ui-library`（[SKILL.md](./skills/frontend/pick-ui-library/SKILL.md)） | `frontend` | 优先选用 Base UI、Sonner、cmdk、Motion、Virtuoso 等成熟前端组件库，避免手写脆弱底层组件 | [emilkowalski/pick-ui-library](https://github.com/emilkowalski/skills/tree/main/skills/pick-ui-library) |
| `/break-ui`（[SKILL.md](./skills/frontend/break-ui/SKILL.md)） | `frontend` | 给组件灌入真实极端数据，覆盖超长姓名、邮箱、RTL、emoji 与 1000 行列表，挂开发态开关并逐条报告排版破坏点 | [emilkowalski/break-ui](https://github.com/emilkowalski/skills/tree/main/skills/break-ui) |
| `/fix-layout-shift`（[SKILL.md](./skills/frontend/fix-layout-shift/SKILL.md)） | `frontend` | 在 Slow 4G 下定位并修复加载期与交互后的布局偏移（CLS），提供修复前后实测记录 | [emilkowalski/fix-layout-shift](https://github.com/emilkowalski/skills/tree/main/skills/fix-layout-shift) |
| `/mobile-native`（[SKILL.md](./skills/frontend/mobile-native/SKILL.md)） | `frontend` | 排查并修复移动端网页破绽，覆盖粘滞 hover、点击高亮、`100dvh`、输入框缩放与安全区 | [emilkowalski/mobile-native](https://github.com/emilkowalski/skills/tree/main/skills/mobile-native) |
| `/review-animations`（[SKILL.md](./skills/frontend/review-animations/SKILL.md)） | `frontend` | 按工艺标准审查动效代码，检查缓动曲线、时长、变换原点、可打断性、GPU 合成与减弱动态效果 | [emilkowalski/review-animations](https://github.com/emilkowalski/skills/tree/main/skills/review-animations) |
| `/interrupt-ui`（[SKILL.md](./skills/frontend/interrupt-ui/SKILL.md)） | `frontend` | 在动画进行到 30%/70% 时快速连点或中途打断，排查并修复跳变、重播、遮罩挡点击等问题 | [emilkowalski/interrupt-ui](https://github.com/emilkowalski/skills/tree/main/skills/interrupt-ui) |
| `/learn-taste`（[SKILL.md](./skills/frontend/learn-taste/SKILL.md)） | `frontend` | 把会话里的视觉与交互改动写入最窄且长期生效的一层：基础组件、lint 检查、局部 `AGENTS.md` 或项目级设计技能 | [emilkowalski/learn-taste](https://github.com/emilkowalski/skills/tree/main/skills/learn-taste) |
| `/shape`（[SKILL.md](./skills/productivity/shape/SKILL.md)） | `productivity` | 用直白语言将模糊想法或需求草稿收敛为带一线来源、禁区、红线与客观验收标准的需求契约，直接衔接 `/puquan-plan` | 自建综合（参考 [ce-brainstorm](https://github.com/EveryInc/compound-engineering-plugin/tree/main/skills/ce-brainstorm)、[ninehills/requirement-polish-zh](https://github.com/ninehills/skills/tree/main/.plugins/requirement-polish-zh/skills/requirement-polish-zh)、`pstack`） |
| `/unslop`（[SKILL.md](./skills/productivity/unslop/SKILL.md)） | `productivity` | 去除中英文文档、发布文案、技术方案与 PPTX 中的 AI 腔与排版问题，内置 `gate.py` 静态检查脚本 | [pstack/unslop](https://github.com/cursor/plugins/tree/main/pstack/skills/unslop)、[tw93/Waza `write`](https://github.com/tw93/Waza/tree/main/skills/write) |

## 安装方式

### 1. 通过 `skills` CLI 安装

适合按需安装单个或全部技能，支持 Claude Code、Cursor、OpenAI Codex、Google Antigravity、Windsurf、OpenCode 等工具：

```bash
# 交互选择或全量安装
npx skills@latest add Puquan/puquan-skills

# 仅安装单个技能（例如 unslop 或 prototype）
npx skills@latest add Puquan/puquan-skills --skill unslop
```

### 2. 本地克隆并软链

适合持续维护或本地修改。运行软链脚本后，全部公开技能默认软链至 `~/.agents/skills` 与 `~/.claude/skills`，覆盖 Pi、Antigravity、Codex、Cursor、OpenCode 与 Claude Code，本地编辑或 `git pull` 即时生效：

```bash
git clone https://github.com/Puquan/puquan-skills.git
cd puquan-skills
./scripts/link-skills.sh --clean
```

`--clean` 会同时清理已退役技能或失效外部软链；如需指定其他目录，可传入 `--dest <dir>`（可重复指定）。

## 调用方式

- Claude Code / Cursor / Google Antigravity / VS Code Copilot：`/skill-name`，如 `/shape`、`/puquan-plan`、`/puquan-work`、`/ui-polish`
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

# 4. 校验技能元数据、双语 README 一致性与测试套件
python3 scripts/check-skills.py
python3 -m unittest discover -s scripts -p 'test_*.py'
```

## 上游致谢与许可

本仓库的技能基于以下开源项目修改或综合而来：

- **[Matt Pocock: `mattpocock/skills`](https://github.com/mattpocock/skills)**（MIT）：`writing-for-agents`、深模块设计词表、审查与调试工作流及分类目录结构。
- **[Emil Kowalski: `emilkowalski/skills`](https://github.com/emilkowalski/skills)**（MIT）：设计工程工艺、动效物理规范、`prototype` 切换器、`break-ui`、`fix-layout-shift`、`mobile-native` 与 `pick-ui-library`。
- **[Lauren Tan (`@poteto`) & Cursor: `cursor/plugins` (`pstack`)](https://github.com/cursor/plugins/tree/main/pstack)**（MIT）：`unslop` 规则密度、`no-comments`、`no-prose` 消融审计、`interrogate`、`correct` 防线固化及行为测试标尺。
- **[Tw93: `tw93/Waza`](https://github.com/tw93/Waza)**（MIT）：中英文写作立场（`Voice > Rules`、`Material Gate`）与确定性中英文标点排版校验。
- **[Google Chrome: `modern-web-guidance`](https://github.com/googlechrome/modern-web-guidance)**（Apache-2.0）：现代 HTML、CSS 与 Web API 最佳实践。
- **[EveryInc: `compound-engineering-plugin`](https://github.com/EveryInc/compound-engineering-plugin)**（MIT）：已定决策溯源、统一规划契约与 PR 分组、`code-review` 切片审查思路。
- **[Ninehills: `ninehills/skills`](https://github.com/ninehills/skills)**（MIT）：需求复述对齐、三路问题分流、四项防漂移锚点与 Herdr（`hc`）常驻 worktree 终端模式。

许可证：[MIT](./LICENSE)
