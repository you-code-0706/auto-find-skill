---
name: auto-find-skill
description: Auto-detect Agent environment, bilingual skill indexing with smart search across platforms
triggers: ["find skills","search skill","recommend skill","skill search","what skill","找技能","推荐技能","查询技能","检索工具","该用什么技能"]
version: 4.0.0
author: cross-agent-skill
---

# Smart Skill Search - Cross-Agent Universal v4

## 1. Agent Adaptation Rules

1. **Auto-detection**: Detect environment variables / config files / process names in order to determine the current Agent.
2. **Manual override**: Specify via `~/.agent-skill-config.yaml` or environment variable `CURRENT_AGENT`.
3. **Skill root directory**: Map to the corresponding global Skill directory based on Agent type.

| Agent | Global Skill Directory |
|-------|----------------------|
| Claude Code | `~/.claude/skills` |
| Trae | `~/.trae-cn/skills` |
| OpenAI Codex CLI | `~/.agents/skills` or `~/.codex/skills` |
| Gemini CLI | `~/.gemini/skills` |
| Cursor | `~/.cursor/skills` |
| Copilot CLI | `~/.copilot/skills` |
| Windsurf | `~/.windsurf/skills` |
| Cline | `~/.cline/skills` |
| Aider | `~/.aider/skills` |
| Kimi Code | `~/.kimi/skills` |
| Qwen Code | `~/.qwen/skills` |

4. **Index storage**: `<Skill root>/skills-compact.txt` (primary, for Grep search) + `<Skill root>/skills-index.json` (full data, for incremental updates)

## 2. Execution Flow (strictly follow)

### Step 1: Grep Compact Index

Use Grep tool to search `<Skill root>/skills-compact.txt` with keywords from user query.

- If the file does not exist, run `python <script path>/index_generator.py zh-CN` to generate it first.
- **Do NOT** read the entire file. Use Grep with targeted keywords only.
- Translate user's non-English keywords to English for Grep (e.g. "界面设计" → "design|UI|frontend|interface").

**Grep strategy** (try in order, stop when results found):
1. **Category keywords**: "testing", "security", "frontend", "backend", "cross-platform", etc.
2. **Platform keywords**: "ios", "android", "web", "desktop", "server", "mobile", etc.
3. **Language keywords**: "flutter", "kotlin", "swift", "react", "python", "rust", etc.
4. **Domain keywords**: "design", "API", "database", "deploy", "video", "content", etc.
5. **Combined**: Use `|` to combine multiple keywords in one Grep call.

### Step 2: Output Results (in user's language)

Output up to 3 matched skills, each containing:
- Name and invoke command (e.g. `/dart-flutter-patterns`)
- Brief description — **translate to user's language** (the compact index is in English, LLM translates on-the-fly)
- Match reason (brief explanation referencing matched categories/platforms/lang)

**i18n rule**: The compact index stores English metadata only. LLM translates name/desc to the user's language when outputting. This supports ANY language without pre-translation.

**Do NOT** read any SKILL.md files before outputting results.
Only read the corresponding SKILL.md when the user explicitly asks for "detailed introduction".

## 3. Index Maintenance Rules

Automatically run incremental index update when any of the following is detected:
1. New skill directory (found a new subdirectory under `<Skill root>` containing SKILL.md)
2. Deleted skill directory
3. SKILL.md file modification time changed

Update command: `python <script path>/index_generator.py --incremental zh-CN`

## 4. Index Files

| File | Format | Purpose |
|------|--------|---------|
| `skills-compact.txt` | Pipe-delimited text, one skill per line | **Primary search target** — optimized for Grep |
| `skills-index.json` | JSON with full metadata | Incremental update tracking, full data access |
| `skills-index.{lang}.md` | Markdown | Human-readable browsing |

**Compact index format** (per line):
```
id | name | desc | categories | platforms | lang
```

## 5. Interaction Examples

### Example 1: Chinese query
```
User: 界面设计的技能
AI: [Grep "design|UI|frontend|interface" in skills-compact.txt]
    1. Design System `/design-system`
      简介：生成或审计设计系统，检查视觉一致性，审查涉及样式的 PR
      匹配理由：categories 含 code-quality，desc 含 design system / visual consistency
    2. Frontend Patterns `/frontend-patterns`
      简介：React、Next.js 的状态管理、性能优化和 UI 最佳实践
      匹配理由：categories 含 web-frontend，desc 含 UI best practices
    3. Accessibility `/accessibility`
      简介：使用 WCAG 2.2 标准设计、实现和审核包容性数字产品
      匹配理由：desc 含 Design inclusive digital products
```

### Example 2: English query
```
User: find skills for REST API design
AI: [Grep "api|REST" in skills-compact.txt]
    1. API Design `/api-design`
      Description: REST API design patterns including resource naming, status codes, pagination...
      Match reason: desc contains REST API design, categories contain web-backend
```

### Example 3: Japanese query
```
User: テスト関連のスキル
AI: [Grep "test|testing|tdd|e2e" in skills-compact.txt]
    1. TDD Workflow `/tdd-workflow`
      説明：テスト駆動開発ワークフロー...
      マッチ理由：categories 含 testing
```

## 6. Script Locations

All scripts are in the `scripts/` subdirectory:

| Script | Purpose |
|--------|---------|
| `agent_detector.py` | Agent auto-detection |
| `skill_scanner.py` | Skill scanning (with tags/categories/platforms/lang extraction) |
| `index_generator.py` | Index generation (compact txt + JSON + Markdown, incremental update) |
| `sync_to_agents.py` | Cross-Agent sync |
| `scheduled_updater.py` | Scheduled update |
