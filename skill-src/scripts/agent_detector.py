#!/usr/bin/env python3
"""Agent auto-detection module - supports mainstream CLI Agents"""
import os
import sys
import json
from pathlib import Path
from typing import Optional, Dict

AGENT_MAP: Dict[str, str] = {
    "claude": "~/.claude/skills",
    "trae": "~/.trae-cn/skills",
    "openai": "~/.agents/skills",
    "gemini": "~/.gemini/skills",
    "cursor": "~/.cursor/skills",
    "copilot": "~/.copilot/skills",
    "windsurf": "~/.windsurf/skills",
    "cline": "~/.cline/skills",
    "aider": "~/.aider/skills",
    "kimi": "~/.kimi/skills",
    "qwen": "~/.qwen/skills"
}

PROCESS_SIGNATURES = {
    "claude": ["claude"],
    "trae": ["trae", "trae-cn"],
    "openai": ["codex", "openai"],
    "gemini": ["gemini"],
    "cursor": ["cursor"],
    "copilot": ["copilot"],
    "windsurf": ["windsurf"],
    "cline": ["cline"],
    "aider": ["aider"],
    "kimi": ["kimi"],
    "qwen": ["qwen"]
}


def detect_agent() -> str:
    env_agent = os.environ.get("CURRENT_AGENT")
    if env_agent and env_agent.lower() in AGENT_MAP:
        return env_agent.lower()

    config_path = Path.home() / ".agent-skill-config.yaml"
    if config_path.exists():
        try:
            import yaml
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                if config and config.get("current_agent"):
                    return config["current_agent"].lower()
        except Exception:
            pass

    try:
        import psutil
        parent = psutil.Process(os.getppid())
        parent_name = parent.name().lower()
        for agent, sigs in PROCESS_SIGNATURES.items():
            if any(sig in parent_name for sig in sigs):
                return agent
    except (ImportError, Exception):
        pass

    return "trae"


def get_skill_root(agent: str = None) -> Path:
    if agent is None:
        agent = detect_agent()

    if agent == "openai":
        codex_path = Path.home() / ".codex" / "skills"
        agents_path = Path.home() / ".agents" / "skills"
        if codex_path.exists():
            return codex_path
        else:
            return agents_path

    default_path = AGENT_MAP.get(agent, "~/.trae-cn/skills")
    return Path(default_path).expanduser()


def get_current_agent_info() -> dict:
    agent = detect_agent()
    return {
        "agent": agent,
        "skill_root": str(get_skill_root(agent))
    }


if __name__ == "__main__":
    print(json.dumps(get_current_agent_info(), indent=2, ensure_ascii=False))
