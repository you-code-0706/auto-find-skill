#!/usr/bin/env python3
"""Scan all skills, extract name/description/tags/platforms/lang/categories with localization support."""
import sys
import json
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent))
from agent_detector import get_skill_root

CATEGORY_KEYWORDS = {
    "cross-platform": [
        "flutter", "compose", "kmp", "multiplatform", "react-native", "ionic",
        "capacitor", "electron", "uni-app", "taro", "cross-platform",
    ],
    "ios": ["swift", "swiftui", "uikit", "apple", "ios", "ipados", "macos"],
    "android": ["android", "jetpack", "compose", "kotlin", "material"],
    "web-frontend": [
        "react", "nextjs", "next.js", "nuxt", "vue", "frontend", "css",
        "html", "tailwind", "vite", "webpack", "turbopack", "web-dev",
    ],
    "web-backend": [
        "nestjs", "express", "django", "laravel", "spring", "backend",
        "api", "rest", "graphql", "ktor", "flask", "fastapi",
    ],
    "testing": [
        "test", "tdd", "e2e", "qa", "verify", "verification", "coverage",
        "pytest", "jest", "junit", "mock",
    ],
    "security": [
        "security", "auth", "vulnerability", "compliance", "hipaa",
        "phi", "encrypt", "csrf", "xss", "injection",
    ],
    "devops": [
        "deploy", "docker", "ci", "cd", "migration", "kubernetes",
        "container", "pipeline", "build", "infrastructure",
    ],
    "ai-ml": [
        "pytorch", "llm", "agent", "model", "ai", "ml", "deep-learning",
        "neural", "foundation-model", "on-device",
    ],
    "database": [
        "postgres", "mysql", "mongodb", "redis", "sqlite", "room",
        "prisma", "drizzle", "clickhouse", "database", "orm",
    ],
    "code-quality": [
        "refactor", "lint", "format", "review", "standards", "quality",
        "clean", "pattern", "architecture",
    ],
    "content-media": [
        "video", "image", "audio", "media", "manim", "remotion",
        "fal.ai", "content", "article", "writing",
    ],
}

PLATFORM_KEYWORDS = {
    "ios": ["ios", "iphone", "ipad", "swift", "swiftui", "uikit", "apple", "macos"],
    "android": ["android", "jetpack", "compose", "kotlin"],
    "web": ["web", "browser", "react", "nextjs", "nuxt", "vue", "html", "css", "frontend", "next.js"],
    "desktop": ["desktop", "electron", "tauri", "compose desktop"],
    "server": ["server", "backend", "api", "nestjs", "django", "spring"],
    "mobile": ["flutter", "mobile", "react-native", "ionic", "capacitor", "app", "kmp", "multiplatform"],
}

LANG_KEYWORDS = {
    "dart": ["dart", "flutter"],
    "kotlin": ["kotlin", "kmp", "compose"],
    "swift": ["swift", "swiftui"],
    "typescript": ["typescript", "nestjs", "nextjs", "nuxt", "react"],
    "python": ["python", "django", "flask", "fastapi", "pytorch"],
    "go": ["go", "golang"],
    "rust": ["rust"],
    "java": ["java", "spring", "quarkus", "jpa"],
    "csharp": ["c#", "csharp", ".net"],
    "cpp": ["c++", "cpp"],
    "perl": ["perl"],
    "php": ["php", "laravel"],
}

ZH_TAG_MAP = {
    "cross-platform": "跨平台",
    "mobile": "移动开发",
    "state management": "状态管理",
    "navigation": "导航",
    "testing": "测试",
    "security": "安全",
    "authentication": "认证",
    "authorization": "授权",
    "database": "数据库",
    "deployment": "部署",
    "docker": "Docker容器",
    "ci/cd": "持续集成",
    "api": "接口",
    "frontend": "前端",
    "backend": "后端",
    "architecture": "架构",
    "clean architecture": "整洁架构",
    "performance": "性能优化",
    "code review": "代码审查",
    "refactoring": "重构",
    "accessibility": "无障碍",
    "design system": "设计系统",
    "monitoring": "监控",
    "caching": "缓存",
    "async": "异步",
    "concurrency": "并发",
    "networking": "网络请求",
    "dependency injection": "依赖注入",
    "serialization": "序列化",
    "orm": "ORM",
    "migration": "迁移",
    "microservice": "微服务",
    "serverless": "无服务器",
    "real-time": "实时",
    "websocket": "WebSocket",
    "graphql": "GraphQL",
    "rest": "REST",
    "full-text search": "全文搜索",
    "analytics": "数据分析",
    "machine learning": "机器学习",
    "on-device": "端侧",
    "video": "视频",
    "image": "图片",
    "audio": "音频",
    "content": "内容",
    "writing": "写作",
    "seo": "SEO",
    "ecommerce": "电商",
    "payment": "支付",
    "billing": "计费",
    "notification": "通知",
    "email": "邮件",
    "social": "社交",
    "healthcare": "医疗",
    "compliance": "合规",
    "logistics": "物流",
    "manufacturing": "制造",
    "energy": "能源",
    "finance": "金融",
    "investor": "投资",
}


def extract_frontmatter(content: str, field: str) -> Optional[str]:
    match = re.search(rf'^{field}:\s*(.+)$', content, re.MULTILINE)
    return match.group(1).strip() if match else None


def extract_tags_from_content(content: str) -> List[str]:
    tags = set()
    for line in content.split('\n'):
        if line.startswith('## ') or line.startswith('### '):
            title = re.sub(r'^#+\s*', '', line).strip()
            title = re.sub(r'[`#]', '', title).strip()
            if title and len(title) < 60:
                tags.add(title.lower())
    when_to_activate = re.search(
        r'(?:##\s*(?:When to Activate|何时激活|When to use|何时使用))(.*?)(?=\n##|\Z)',
        content, re.DOTALL | re.IGNORECASE,
    )
    if when_to_activate:
        text = when_to_activate.group(1)
        for phrase in re.findall(r'-\s*(.+)', text):
            phrase = phrase.strip().rstrip('.')
            if 3 < len(phrase) < 80:
                tags.add(phrase.lower())
    return list(tags)


def _word_match(text: str, keywords: List[str]) -> bool:
    for kw in keywords:
        if re.search(re.escape(kw), text, re.IGNORECASE):
            return True
    return False


def determine_categories(name: str, desc: str) -> List[str]:
    text = f"{name} {desc}".lower()
    categories = []
    for cat, keywords in CATEGORY_KEYWORDS.items():
        if _word_match(text, keywords):
            categories.append(cat)
    return categories if categories else ["other"]


def determine_platforms(name: str, desc: str) -> List[str]:
    text = f"{name} {desc}".lower()
    platforms = []
    for platform, keywords in PLATFORM_KEYWORDS.items():
        if _word_match(text, keywords):
            platforms.append(platform)
    return platforms


def determine_lang(name: str, desc: str) -> List[str]:
    text = f"{name} {desc}".lower()
    langs = []
    for lang, keywords in LANG_KEYWORDS.items():
        if _word_match(text, keywords):
            langs.append(lang)
    return langs


def generate_zh_tags(tags: List[str], desc: str) -> List[str]:
    zh_tags = []
    text = f"{' '.join(tags)} {desc}".lower()
    for en_tag, zh_tag in ZH_TAG_MAP.items():
        if re.search(r'\b' + re.escape(en_tag) + r'\b', text):
            zh_tags.append(zh_tag)
    return zh_tags


def get_localized_info(skill_dir: Path, lang: str = "zh-CN") -> Tuple[Optional[str], Optional[str], bool]:
    localized_md = skill_dir / f"SKILL.{lang}.md"
    source_md = skill_dir / "SKILL.md"
    if localized_md.exists():
        content = localized_md.read_text(encoding="utf-8")
        name = extract_frontmatter(content, "name")
        desc = extract_frontmatter(content, "description")
        if name or desc:
            return name, desc, True
    if source_md.exists():
        content = source_md.read_text(encoding="utf-8")
        return extract_frontmatter(content, "name"), extract_frontmatter(content, "description"), False
    return skill_dir.name, "", False


def scan_skill(skill_dir: Path, lang: str = "zh-CN") -> Dict:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return None
    content = skill_md.read_text(encoding="utf-8")
    name_en = extract_frontmatter(content, "name") or skill_dir.name
    desc_en = extract_frontmatter(content, "description") or ""
    content_tags = extract_tags_from_content(content)
    name_zh, desc_zh, translated = get_localized_info(skill_dir, lang)
    categories = determine_categories(name_en, desc_en)
    platforms = determine_platforms(name_en, desc_en)
    lang_prog = determine_lang(name_en, desc_en)
    zh_tags = generate_zh_tags(content_tags, desc_en)
    all_tags = list(set(content_tags + zh_tags))[:20]
    return {
        "id": skill_dir.name,
        "name": name_en,
        "name_zh": name_zh,
        "desc": desc_en,
        "desc_zh": desc_zh,
        "tags": all_tags,
        "platforms": platforms,
        "lang": lang_prog,
        "categories": categories,
        "translated": translated,
        "mtime": skill_md.stat().st_mtime,
    }


def scan_skills(skill_root: Path = None, lang: str = "zh-CN") -> List[Dict]:
    if skill_root is None:
        skill_root = get_skill_root()
    skill_root = Path(skill_root)
    if not skill_root.exists():
        return []
    skills = []
    for skill_dir in sorted(skill_root.iterdir()):
        if not skill_dir.is_dir():
            continue
        if skill_dir.name.startswith('__') or skill_dir.name == 'scripts':
            continue
        skill = scan_skill(skill_dir, lang)
        if skill:
            skills.append(skill)
    return skills


def scan_skills_incremental(skill_root: Path, index_meta: Dict = None, lang: str = "zh-CN") -> Tuple[List[Dict], List[str]]:
    if skill_root is None:
        skill_root = get_skill_root()
    skill_root = Path(skill_root)
    if not skill_root.exists():
        return [], []
    current = {}
    for skill_dir in skill_root.iterdir():
        if not skill_dir.is_dir():
            continue
        if skill_dir.name.startswith('__') or skill_dir.name == 'scripts':
            continue
        skill_md = skill_dir / "SKILL.md"
        if skill_md.exists():
            current[skill_dir.name] = skill_md.stat().st_mtime
    indexed = index_meta.get("skills_mtime", {}) if index_meta else {}
    added_folders = [f for f in current if f not in indexed]
    removed_folders = [f for f in indexed if f not in current]
    modified_folders = [f for f in current if f in indexed and current[f] != indexed[f]]
    changed_folders = added_folders + modified_folders
    changed_skills = []
    for folder in changed_folders:
        skill_dir = skill_root / folder
        skill = scan_skill(skill_dir, lang)
        if skill:
            changed_skills.append(skill)
    return changed_skills, removed_folders


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else None
    lang = sys.argv[2] if len(sys.argv) > 2 else "zh-CN"
    if root:
        skills = scan_skills(Path(root), lang)
    else:
        skills = scan_skills(lang=lang)
    print(json.dumps(skills, ensure_ascii=False, indent=2))
