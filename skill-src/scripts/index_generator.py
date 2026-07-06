#!/usr/bin/env python3
"""Generate structured JSON skill index with bilingual fields, tags, categories, and incremental update support."""
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from agent_detector import get_skill_root, get_current_agent_info
from skill_scanner import scan_skills, scan_skills_incremental


def build_categories_map(skills):
    categories = {}
    for skill in skills:
        for cat in skill.get("categories", []):
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(skill["id"])
    return categories


def generate_json_index(skills, agent_name, target_lang="zh-CN"):
    categories = build_categories_map(skills)
    skills_mtime = {}
    skills_data = []
    for skill in skills:
        skills_mtime[skill["id"]] = skill["mtime"]
        skill_data = {
            "id": skill["id"],
            "name": skill["name"],
            "name_zh": skill.get("name_zh"),
            "desc": skill["desc"],
            "desc_zh": skill.get("desc_zh"),
            "tags": skill.get("tags", []),
            "platforms": skill.get("platforms", []),
            "lang": skill.get("lang"),
            "categories": skill.get("categories", []),
            "translated": skill.get("translated", False),
        }
        skills_data.append(skill_data)
    index = {
        "version": 4,
        "agent": agent_name,
        "updated": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "count": len(skills_data),
        "categories": categories,
        "skills": skills_data,
        "_meta": {
            "skills_mtime": skills_mtime,
        },
    }
    return index


def generate_compact_index(index_data):
    lines = [
        f"# skill-compact | {index_data['count']} skills | {index_data['updated']}",
        "# format: id | name | desc | categories | platforms | lang",
        "# i18n: LLM translates name/desc to user's language when outputting results",
        "",
    ]
    for skill in index_data["skills"]:
        name = skill["name"] or skill["id"]
        desc = skill.get("desc") or ""
        if len(desc) > 120:
            desc = desc[:117] + "..."
        cats = ",".join(skill.get("categories", []))
        plats = ",".join(skill.get("platforms", []))
        langs = ",".join(skill.get("lang", []))
        lines.append(f"{skill['id']} | {name} | {desc} | {cats} | {plats} | {langs}")
    return "\n".join(lines)


def generate_md_index(index_data, target_lang="zh-CN"):
    I18N = {
        "zh-CN": {"title": "技能索引", "cmd": "调用命令", "desc": "简介", "tags": "标签", "platforms": "平台", "categories": "分类", "original": "原文名称", "updated": "最后更新", "total": "技能总数"},
        "zh-TW": {"title": "技能索引", "cmd": "調用命令", "desc": "簡介", "tags": "標籤", "platforms": "平台", "categories": "分類", "original": "原名稱", "updated": "最後更新", "total": "技能總數"},
    }
    lang_names = {
        "zh-CN": "简体中文", "zh-TW": "繁體中文", "en-US": "English",
        "ja-JP": "日本語", "ko-KR": "한국어",
    }
    lang_display = lang_names.get(target_lang, target_lang)
    i18n = I18N.get(target_lang, {"title": "Skill Index", "cmd": "Command", "desc": "Description", "tags": "Tags", "platforms": "Platforms", "categories": "Categories", "original": "Original Name", "updated": "Last Updated", "total": "Total Skills"})
    lines = [
        f"# {i18n['title']} - {lang_display}",
        f"# Agent: {index_data['agent']}",
        f"# {i18n['updated']}：{index_data['updated']}",
        f"# {i18n['total']}：{index_data['count']}",
        "",
    ]
    for skill in index_data["skills"]:
        if target_lang.startswith("zh"):
            display_name = skill.get("name_zh") or skill["name"]
            display_desc = skill.get("desc_zh") or skill["desc"]
        else:
            display_name = skill["name"]
            display_desc = skill["desc"]
        lines.append(f"## {display_name}")
        lines.append(f"- {i18n['cmd']}：/{skill['id']}")
        lines.append(f"- {i18n['desc']}：{display_desc}")
        if skill.get("tags"):
            lines.append(f"- {i18n['tags']}：{', '.join(skill['tags'])}")
        if skill.get("platforms"):
            lines.append(f"- {i18n['platforms']}：{', '.join(skill['platforms'])}")
        if skill.get("categories"):
            lines.append(f"- {i18n['categories']}：{', '.join(skill['categories'])}")
        lines.append(f"- {i18n['original']}：{skill['name']}")
        lines.append("")
    return "\n".join(lines)


def generate_index(target_lang="zh-CN", skill_root=None, incremental=False):
    if skill_root is None:
        agent_info = get_current_agent_info()
        skill_root = Path(agent_info["skill_root"])
        agent_name = agent_info["agent"]
    else:
        agent_name = "unknown"
    skill_root = Path(skill_root)
    skill_root.mkdir(parents=True, exist_ok=True)

    json_index_path = skill_root / "skills-index.json"
    compact_path = skill_root / "skills-compact.txt"
    md_index_path = skill_root / f"skills-index.{target_lang}.md"

    if incremental and json_index_path.exists():
        with open(json_index_path, "r", encoding="utf-8") as f:
            existing_index = json.load(f)
        index_meta = existing_index.get("_meta", {})
        changed_skills, removed_folders = scan_skills_incremental(skill_root, index_meta, target_lang)
        if not changed_skills and not removed_folders:
            print(f"✅ No changes detected, index is up-to-date: {json_index_path}")
            return json_index_path
        existing_skills = {s["id"]: s for s in existing_index.get("skills", [])}
        for skill in changed_skills:
            existing_skills[skill["id"]] = skill
        for folder in removed_folders:
            existing_skills.pop(folder, None)
        skills = list(existing_skills.values())
        print(f"🔄 Incremental update: {len(changed_skills)} changed, {len(removed_folders)} removed")
    else:
        skills = scan_skills(skill_root, target_lang)
        if not skills:
            print(f"⚠️ No skills found in {skill_root}")
            return None
        print(f"📋 Full scan: {len(skills)} skills found")

    index_data = generate_json_index(skills, agent_name, target_lang)
    with open(json_index_path, "w", encoding="utf-8") as f:
        json.dump(index_data, f, ensure_ascii=True, separators=(',', ':'))
    print(f"✅ JSON index generated: {json_index_path}")

    compact_content = generate_compact_index(index_data)
    with open(compact_path, "w", encoding="utf-8") as f:
        f.write(compact_content)
    print(f"✅ Compact index generated: {compact_path}")

    md_content = generate_md_index(index_data, target_lang)
    with open(md_index_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"✅ Markdown index generated: {md_index_path}")

    return json_index_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate skill index")
    parser.add_argument("lang", nargs="?", default="zh-CN", help="Target language (default: zh-CN)")
    parser.add_argument("--root", default=None, help="Skill root directory")
    parser.add_argument("--incremental", action="store_true", help="Incremental update mode")
    args = parser.parse_args()
    generate_index(args.lang, Path(args.root) if args.root else None, args.incremental)
