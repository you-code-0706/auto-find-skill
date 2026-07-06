# auto-find-skill

> 跨 Agent 智能技能检索与索引系统 v4.0

自动检测 AI 编程 Agent 环境，扫描并索引所有已安装技能，通过 Grep 实现即时搜索 —— LLM 驱动的国际化支持任意语言，无需预翻译。

## 功能特性

- **Grep 优先搜索** — 一次 Grep 调用即可从精简文本索引中找到匹配技能
- **LLM 驱动国际化** — 精简索引仅存储英文元数据，LLM 即时翻译为用户语言（中文、日文、韩文等）
- **Agent 自动检测** — 通过环境变量、配置文件或进程签名自动识别当前使用的 AI 编程 Agent
- **增量更新** — 仅重新索引发生变化的技能，无需全量重建
- **跨 Agent 同步** — 将技能索引同步到所有支持的 Agent 目录
- **定时更新** — 支持 cron 定时任务保持索引最新

## 支持的 Agent

| Agent | 技能目录 |
|-------|---------|
| Claude Code | `~/.claude/skills` |
| Trae | `~/.trae-cn/skills` |
| OpenAI Codex CLI | `~/.codex/skills` 或 `~/.agents/skills` |
| Gemini CLI | `~/.gemini/skills` |
| Cursor | `~/.cursor/skills` |
| Copilot CLI | `~/.copilot/skills` |
| Windsurf | `~/.windsurf/skills` |
| Cline | `~/.cline/skills` |
| Aider | `~/.aider/skills` |
| Kimi Code | `~/.kimi/skills` |
| Qwen Code | `~/.qwen/skills` |

## 项目结构

```
auto-find-skill/
├── install.ps1                          # Windows 安装脚本
├── install.sh                           # Linux/macOS 安装脚本
├── skill-src/
│   ├── SKILL.md                         # 技能定义（英文）
│   ├── SKILL.zh-CN.md                   # 技能定义（中文）
│   └── scripts/
│       ├── agent_detector.py            # Agent 自动检测
│       ├── skill_scanner.py             # 技能扫描与元数据提取
│       ├── index_generator.py           # 索引生成（精简 txt + JSON + Markdown）
│       ├── sync_to_agents.py            # 跨 Agent 索引同步
│       └── scheduled_updater.py         # 定时索引更新
└── templates/
    └── agent-config.example.yaml        # Agent 配置示例
```

## 安装

### 前置要求

- Python 3.8+

### Windows

```powershell
.\install.ps1
```

### Linux / macOS

```bash
chmod +x install.sh
./install.sh
```

安装程序将自动执行以下步骤：

1. 检测 Python 并验证版本
2. 自动检测当前 AI Agent（或从配置文件读取）
3. 映射到对应的技能目录
4. 将技能文件复制到 `<技能根目录>/auto-find-skill/`
5. 生成初始技能索引（精简 txt + JSON + Markdown）

### 手动指定 Agent

如果自动检测不生效，可以创建 `~/.agent-skill-config.yaml`：

```yaml
current_agent: trae
default_language: zh-CN
```

或设置环境变量：

```bash
export CURRENT_AGENT=claude
```

## 使用方法

### 工作原理（v4）

当你向 AI Agent 询问技能（例如"找技能：REST API 设计"）时，系统会：

1. **Grep 精简索引** — 搜索 `<技能根目录>/skills-compact.txt`，将用户关键词翻译为英文后 Grep（一次调用）
2. **翻译并输出** — LLM 将匹配结果翻译为用户语言，返回前 3 条

**相比 v3 的性能提升：**

| 指标 | v3（旧） | v4（新） |
|------|----------|----------|
| 主索引文件 | `skills-index.json` (236 KB) | `skills-compact.txt` (35 KB) |
| 体积比 | 1x | **缩小 6.7 倍** |
| 搜索方式 | 读取 JSON → 写 Python 脚本 → 执行 | **一次 Grep 调用** |
| 工具调用次数 | 5-8 次 | **1-2 次** |
| 编码问题 | JSON 中文在 Grep 中乱码 | 纯英文，Grep 完美工作 |
| 国际化 | 预翻译 `desc_zh`/`name_zh`（仅中文） | **LLM 即时翻译（任意语言）** |

### 搜索示例

**中文查询：**
```
用户：界面设计的技能
AI：[Grep "design|UI|frontend|interface" 在 skills-compact.txt]
    1. Design System /design-system
      简介：生成或审计设计系统，检查视觉一致性，审查涉及样式的 PR
      匹配理由：categories 含 code-quality，desc 含 design system / visual consistency
    2. Frontend Patterns /frontend-patterns
      简介：React、Next.js 的状态管理、性能优化和 UI 最佳实践
      匹配理由：categories 含 web-frontend，desc 含 UI best practices
```

**英文查询：**
```
User: find skills for REST API design
AI: [Grep "api|REST" in skills-compact.txt]
    1. API Design /api-design
      Description: REST API design patterns including resource naming, status codes, pagination...
      Match reason: desc contains REST API design, categories contain web-backend
```

**日文查询：**
```
User: テスト関連のスキル
AI: [Grep "test|testing|tdd|e2e" in skills-compact.txt]
    1. TDD Workflow /tdd-workflow
      説明：テスト駆動開発ワークフロー...
      マッチ理由：categories 含 testing
```

### 命令行工具

**生成完整索引：**
```bash
python scripts/index_generator.py zh-CN
```

**增量更新：**
```bash
python scripts/index_generator.py --incremental zh-CN
```

**指定技能根目录：**
```bash
python scripts/index_generator.py zh-CN --root /path/to/skills
```

**同步索引到所有 Agent：**
```bash
python scripts/sync_to_agents.py zh-CN
```

**定时更新：**
```bash
python scripts/scheduled_updater.py --lang zh-CN --incremental
python scripts/scheduled_updater.py --agent claude --incremental
```

**检测当前 Agent：**
```bash
python scripts/agent_detector.py
```

## 索引文件说明

| 文件 | 格式 | 用途 |
|------|------|------|
| `skills-compact.txt` | 管道分隔文本，每行一个技能 | **主搜索目标** — 为 Grep 优化 |
| `skills-index.json` | JSON 完整元数据 | 增量更新追踪、完整数据访问 |
| `skills-index.{lang}.md` | Markdown | 人工浏览 |

### 精简索引格式

`skills-compact.txt` 每行格式：
```
id | name | desc | categories | platforms | lang
```

示例：
```
design-system | design-system | Use this skill to generate or audit design systems, check visual consistency... | code-quality |  | 
frontend-patterns | frontend-patterns | Frontend development patterns for React, Next.js, state management... | web-frontend,database,code-quality | web | typescript
```

### JSON 索引字段

| 字段 | 说明 |
|------|------|
| `categories` | 分类映射，如 `{"cross-platform": ["dart-flutter-patterns", ...]}` |
| `skills[].id` | 技能文件夹名（即调用命令） |
| `skills[].name` | 英文名称 |
| `skills[].name_zh` | 中文名称（来自 SKILL.zh-CN.md） |
| `skills[].desc` | 英文描述 |
| `skills[].desc_zh` | 中文描述（来自 SKILL.zh-CN.md） |
| `skills[].tags` | 关键词标签 |
| `skills[].platforms` | 目标平台（ios/android/web/desktop/server） |
| `skills[].lang` | 主要编程语言 |
| `skills[].categories` | 所属分类列表 |
| `skills[].translated` | 是否有中文翻译文件 |

## Grep 搜索策略

搜索时，将用户的非英文关键词翻译为英文，用 `|` 组合多个关键词一次 Grep：

1. **分类关键词** — "testing", "security", "frontend", "backend", "cross-platform"
2. **平台关键词** — "ios", "android", "web", "desktop", "server", "mobile"
3. **语言关键词** — "flutter", "kotlin", "swift", "react", "python", "rust"
4. **领域关键词** — "design", "API", "database", "deploy", "video", "content"
5. **组合搜索** — 用 `|` 组合多个关键词一次 Grep

## 自动分类

技能根据关键词自动归类：

| 分类 | 关键词 |
|------|--------|
| cross-platform | flutter, compose, kmp, react-native, electron... |
| ios | swift, swiftui, uikit, apple... |
| android | android, jetpack, compose, kotlin... |
| web-frontend | react, nextjs, vue, css, tailwind... |
| web-backend | nestjs, django, laravel, spring, api... |
| testing | test, tdd, e2e, coverage, pytest... |
| security | security, auth, compliance, csrf, xss... |
| devops | deploy, docker, ci, cd, kubernetes... |
| ai-ml | pytorch, llm, agent, model, deep-learning... |
| database | postgres, mysql, redis, prisma, orm... |
| code-quality | refactor, lint, review, architecture... |
| content-media | video, image, audio, manim, remotion... |

## 配置说明

### Agent 配置 (`~/.agent-skill-config.yaml`)

```yaml
current_agent: trae
default_language: zh-CN
```

## 许可证

MIT
