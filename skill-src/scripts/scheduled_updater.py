#!/usr/bin/env python3
"""Scheduled updater - regenerate or incrementally update skill index."""
import sys
import argparse
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from agent_detector import detect_agent, get_skill_root
from index_generator import generate_index


def run_update(target_lang="zh-CN", agent=None, incremental=False):
    if agent:
        import os
        os.environ["CURRENT_AGENT"] = agent

    detected = detect_agent()
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Updating index for agent: {detected}")

    result = generate_index(target_lang, incremental=incremental)
    if result:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Update complete: {result}")
    else:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Update failed: no skills found")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scheduled skill index updater")
    parser.add_argument("--lang", default="zh-CN", help="Target language (default: zh-CN)")
    parser.add_argument("--agent", default=None, help="Force agent type (e.g. claude, trae)")
    parser.add_argument("--incremental", action="store_true", help="Incremental update mode (only update changed skills)")
    args = parser.parse_args()

    run_update(args.lang, args.agent, args.incremental)
