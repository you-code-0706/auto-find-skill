# auto-find-skill

> Cross-Agent Smart Skill Search & Indexing System v4.0

Auto-detect your AI coding agent environment, scan and index all installed skills, and provide instant skill search via Grep — with LLM-powered i18n that supports ANY language without pre-translation.

## Features

- **Grep-First Search** — One Grep call finds matching skills instantly from a compact text index 
- **LLM-Powered i18n** — Compact index stores English metadata only; LLM translates to user's language on-the-fly (Chinese, Japanese, Korean, etc.)
- **Auto Agent Detection** — Automatically identifies which AI coding agent you're using via environment variables, config files, or process signatures
- **Incremental Updates** — Only re-indexes changed skills instead of full rebuilds
- **Cross-Agent Sync** — Sync skill indexes across all supported agent directories
- **Scheduled Updates** — Cron-friendly updater for keeping indexes fresh

## Supported Agents

| Agent | Skill Directory |
|-------|----------------|
| Claude Code | `~/.claude/skills` |
| Trae | `~/.trae-cn/skills` |
| OpenAI Codex CLI | `~/.codex/skills` or `~/.agents/skills` |
| Gemini CLI | `~/.gemini/skills` |
| Cursor | `~/.cursor/skills` |
| Copilot CLI | `~/.copilot/skills` |
| Windsurf | `~/.windsurf/skills` |
| Cline | `~/.cline/skills` |
| Aider | `~/.aider/skills` |
| Kimi Code | `~/.kimi/skills` |
| Qwen Code | `~/.qwen/skills` |

## Project Structure

```
auto-find-skill/
├── install.ps1                          # Windows installation script
├── install.sh                           # Linux/macOS installation script
├── skill-src/
│   ├── SKILL.md                         # Skill definition (English)
│   ├── SKILL.zh-CN.md                   # Skill definition (Chinese)
│   └── scripts/
│       ├── agent_detector.py            # Agent auto-detection
│       ├── skill_scanner.py             # Skill scanning & metadata extraction
│       ├── index_generator.py           # Index generation (compact txt + JSON + Markdown)
│       ├── sync_to_agents.py            # Cross-agent index sync
│       └── scheduled_updater.py         # Scheduled index updater
└── templates/
    └── agent-config.example.yaml        # Example agent config
```

## Installation

### Prerequisites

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

The installer will:

1. Detect Python and verify version
2. Auto-detect your current AI agent (or read from config)
3. Map to the correct skill directory
4. Copy skill files to `<SkillRoot>/auto-find-skill/`
5. Generate the initial skill index (compact txt + JSON + Markdown)

### Manual Agent Selection

If auto-detection doesn't work, create `~/.agent-skill-config.yaml`:

```yaml
current_agent: trae
default_language: zh-CN
```

Or set the environment variable:

```bash
export CURRENT_AGENT=claude
```

## Usage

### How It Works (v4)

When you ask your AI agent to find skills (e.g., "find skills for REST API design"), the system:

1. **Grep the compact index** — Searches `<SkillRoot>/skills-compact.txt` with translated keywords (one Grep call)
2. **Translate & output** — LLM translates matched results to user's language and returns top 3

**Why this is faster than v3:**

| Metric | v3 (old) | v4 (new) |
|--------|----------|----------|
| Primary index | `skills-index.json` (236 KB) | `skills-compact.txt` (35 KB) |
| Size ratio | 1x | **6.7x smaller** |
| Search method | Read JSON → write Python script → execute | **One Grep call** |
| Tool calls needed | 5-8 | **1-2** |
| Encoding issues | JSON Chinese garbled in Grep | Pure English, Grep works perfectly |
| i18n | Pre-translated `desc_zh`/`name_zh` (Chinese only) | **LLM translates on-the-fly (any language)** |

### Search Examples

**Chinese query:**
```
User: 界面设计的技能
AI: [Grep "design|UI|frontend|interface" in skills-compact.txt]
    1. Design System /design-system
      简介：生成或审计设计系统，检查视觉一致性，审查涉及样式的 PR
      匹配理由：categories 含 code-quality，desc 含 design system / visual consistency
    2. Frontend Patterns /frontend-patterns
      简介：React、Next.js 的状态管理、性能优化和 UI 最佳实践
      匹配理由：categories 含 web-frontend，desc 含 UI best practices
```

**English query:**
```
User: find skills for REST API design
AI: [Grep "api|REST" in skills-compact.txt]
    1. API Design /api-design
      Description: REST API design patterns including resource naming, status codes, pagination...
      Match reason: desc contains REST API design, categories contain web-backend
```

**Japanese query:**
```
User: テスト関連のスキル
AI: [Grep "test|testing|tdd|e2e" in skills-compact.txt]
    1. TDD Workflow /tdd-workflow
      説明：テスト駆動開発ワークフロー...
      マッチ理由：categories 含 testing
```

### Command-Line Tools

**Generate full index:**
```bash
python scripts/index_generator.py zh-CN
```

**Incremental update:**
```bash
python scripts/index_generator.py --incremental zh-CN
```

**Specify skill root directory:**
```bash
python scripts/index_generator.py zh-CN --root /path/to/skills
```

**Sync index to all agents:**
```bash
python scripts/sync_to_agents.py zh-CN
```

**Scheduled update:**
```bash
python scripts/scheduled_updater.py --lang zh-CN --incremental
python scripts/scheduled_updater.py --agent claude --incremental
```

**Detect current agent:**
```bash
python scripts/agent_detector.py
```

## Index Files

| File | Format | Purpose |
|------|--------|---------|
| `skills-compact.txt` | Pipe-delimited text, one skill per line | **Primary search target** — optimized for Grep |
| `skills-index.json` | JSON with full metadata | Incremental update tracking, full data access |
| `skills-index.{lang}.md` | Markdown | Human-readable browsing |

### Compact Index Format

Each line in `skills-compact.txt`:
```
id | name | desc | categories | platforms | lang
```

Example:
```
design-system | design-system | Use this skill to generate or audit design systems, check visual consistency... | code-quality |  | 
frontend-patterns | frontend-patterns | Frontend development patterns for React, Next.js, state management... | web-frontend,database,code-quality | web | typescript
```

### JSON Index Fields

| Field | Description |
|-------|-------------|
| `categories` | Category mapping, e.g. `{"cross-platform": ["dart-flutter-patterns", ...]}` |
| `skills[].id` | Skill folder name (also the invoke command) |
| `skills[].name` | English name |
| `skills[].name_zh` | Chinese name (from SKILL.zh-CN.md) |
| `skills[].desc` | English description |
| `skills[].desc_zh` | Chinese description (from SKILL.zh-CN.md) |
| `skills[].tags` | Keyword tags |
| `skills[].platforms` | Target platforms (ios/android/web/desktop/server) |
| `skills[].lang` | Primary programming language |
| `skills[].categories` | Category list |
| `skills[].translated` | Whether a Chinese translation file exists |

## Grep Strategy

When searching, translate user's non-English keywords to English and use Grep with `|` to combine:

1. **Category keywords** — "testing", "security", "frontend", "backend", "cross-platform"
2. **Platform keywords** — "ios", "android", "web", "desktop", "server", "mobile"
3. **Language keywords** — "flutter", "kotlin", "swift", "react", "python", "rust"
4. **Domain keywords** — "design", "API", "database", "deploy", "video", "content"
5. **Combined** — Use `|` to combine multiple keywords in one Grep call

## Category Classification

Skills are automatically classified into categories based on keyword matching:

| Category | Keywords |
|----------|----------|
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

## Configuration

### Agent Config (`~/.agent-skill-config.yaml`)

```yaml
current_agent: trae
default_language: zh-CN
```

## License

MIT
