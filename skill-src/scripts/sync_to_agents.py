#!/usr/bin/env python3
"""Sync current Agent's index to all supported Agent directories"""
import sys
from pathlib import Path
import shutil

sys.path.insert(0, str(Path(__file__).parent))
from agent_detector import AGENT_MAP, get_skill_root


def sync_index_to_all_agents(source_lang: str = "zh-CN"):
    source_root = get_skill_root()
    source_json = source_root / "skills-index.json"
    source_compact = source_root / "skills-compact.txt"
    source_md = source_root / f"skills-index.{source_lang}.md"

    if not source_json.exists() and not source_compact.exists() and not source_md.exists():
        print(f"❌ No index files found in: {source_root}")
        return

    synced = 0
    for agent_name, rel_path in AGENT_MAP.items():
        dest_root = Path(rel_path).expanduser()
        if dest_root == source_root:
            continue
        dest_root.mkdir(parents=True, exist_ok=True)
        if source_json.exists():
            shutil.copy2(source_json, dest_root / "skills-index.json")
        if source_compact.exists():
            shutil.copy2(source_compact, dest_root / "skills-compact.txt")
        if source_md.exists():
            shutil.copy2(source_md, dest_root / f"skills-index.{source_lang}.md")
        print(f"📋 Synced to {agent_name}: {dest_root}")
        synced += 1

    print(f"✅ Synced to {synced} agent directories")


if __name__ == "__main__":
    lang = sys.argv[1] if len(sys.argv) > 1 else "zh-CN"
    sync_index_to_all_agents(lang)
