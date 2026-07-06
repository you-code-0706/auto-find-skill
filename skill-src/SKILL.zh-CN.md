---
name: auto-find-skill
description: 自动检测Agent环境，支持多语言翻译，跨平台技能索引与智能检索
triggers: ["找技能","推荐技能","查询技能","检索工具","该用什么技能","find skills","search skill"]
version: 4.0.0
author: cross-agent-skill
---

# 智能技能检索 - 跨 Agent 通用版 v4

## 一、Agent 适配规则

1. **自动检测**：按顺序检测环境变量/配置文件/进程名，确定当前 Agent。
2. **手动指定**：通过 `~/.agent-skill-config.yaml` 或环境变量 `CURRENT_AGENT` 指定。
3. **技能根目录**：根据 Agent 类型映射到对应全局 Skill 目录。

| Agent | 全局 Skill 目录 |
|-------|----------------|
| Claude Code | `~/.claude/skills` |
| Trae | `~/.trae-cn/skills` |
| OpenAI Codex CLI | `~/.agents/skills` 或 `~/.codex/skills` |
| Gemini CLI | `~/.gemini/skills` |
| Cursor | `~/.cursor/skills` |
| Copilot CLI | `~/.copilot/skills` |
| Windsurf | `~/.windsurf/skills` |
| Cline | `~/.cline/skills` |
| Aider | `~/.aider/skills` |
| Kimi Code | `~/.kimi/skills` |
| Qwen Code | `~/.qwen/skills` |

4. **索引存储**：`<Skill根目录>/skills-compact.txt`（主索引，用于 Grep 搜索）+ `<Skill根目录>/skills-index.json`（完整数据，用于增量更新）

## 二、执行流程（严格遵守）

### 第一步：Grep 精简索引

使用 Grep 工具搜索 `<Skill根目录>/skills-compact.txt`，关键词来自用户查询。

- 如果文件不存在，运行 `python <脚本路径>/index_generator.py zh-CN` 生成后重新搜索。
- **禁止**读取整个文件，只用 Grep 按关键词搜索。
- 将用户的非英文关键词翻译为英文再 Grep（如"界面设计"→ "design|UI|frontend|interface"）。

**Grep 策略**（按顺序尝试，找到结果即停）：
1. **分类关键词**："testing", "security", "frontend", "backend", "cross-platform" 等
2. **平台关键词**："ios", "android", "web", "desktop", "server", "mobile" 等
3. **语言关键词**："flutter", "kotlin", "swift", "react", "python", "rust" 等
4. **领域关键词**："design", "API", "database", "deploy", "video", "content" 等
5. **组合搜索**：用 `|` 组合多个关键词一次 Grep

### 第二步：输出结果（使用用户语言）

输出最多 3 条匹配技能，每条包含：
- 名称和调用命令（如 `/dart-flutter-patterns`）
- 简介 — **翻译为用户语言**（精简索引为英文，LLM 即时翻译）
- 匹配理由（简述为何匹配，引用匹配到的 categories/platforms/lang）

**国际化规则**：精简索引仅存储英文元数据。LLM 在输出时将 name/desc 翻译为用户语言。这天然支持任意语言，无需预翻译。

**禁止**在输出结果之前读取任何 SKILL.md 文件。
仅在用户明确要求"详细介绍"时，才读取对应 SKILL.md。

## 三、索引维护规则

当检测到以下情况时，自动运行增量索引更新：
1. 新增技能目录（发现 `<Skill根目录>` 下有新子目录包含 SKILL.md）
2. 删除技能目录
3. SKILL.md 文件修改时间变化

更新命令：`python <脚本路径>/index_generator.py --incremental zh-CN`

## 四、索引文件说明

| 文件 | 格式 | 用途 |
|------|------|------|
| `skills-compact.txt` | 管道分隔文本，每行一个技能 | **主搜索目标** — 为 Grep 优化 |
| `skills-index.json` | JSON 完整元数据 | 增量更新追踪、完整数据访问 |
| `skills-index.{lang}.md` | Markdown | 人工浏览 |

**精简索引格式**（每行）：
```
id | name | desc | categories | platforms | lang
```

## 五、交互示例

### 示例 1：中文查询
```
用户：界面设计的技能
AI：[Grep "design|UI|frontend|interface" 在 skills-compact.txt]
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

### 示例 2：英文查询
```
User: find skills for REST API design
AI: [Grep "api|REST" in skills-compact.txt]
    1. API Design `/api-design`
      Description: REST API design patterns including resource naming, status codes, pagination...
      Match reason: desc contains REST API design, categories contain web-backend
```

### 示例 3：日文查询
```
User: テスト関連のスキル
AI: [Grep "test|testing|tdd|e2e" in skills-compact.txt]
    1. TDD Workflow `/tdd-workflow`
      説明：テスト駆動開発ワークフロー...
      マッチ理由：categories 含 testing
```

## 六、脚本位置

所有脚本位于 `scripts/` 子目录下：

| 脚本 | 用途 |
|------|------|
| `agent_detector.py` | Agent 自动检测 |
| `skill_scanner.py` | 技能扫描（含 tags/categories/platforms/lang 提取） |
| `index_generator.py` | 索引生成（精简 txt + JSON + Markdown、增量更新） |
| `sync_to_agents.py` | 跨 Agent 同步 |
| `scheduled_updater.py` | 定时更新 |
