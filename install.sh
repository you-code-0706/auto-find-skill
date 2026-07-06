#!/bin/bash
set -e

echo "🚀 Starting Cross-Agent Skill Search Package installation..."

# Detect Python
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 not found. Please install Python 3.8+"
    exit 1
fi

echo "✅ Found Python: $(python3 --version)"

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
MAJOR=$(echo "$PYTHON_VERSION" | cut -d. -f1)
MINOR=$(echo "$PYTHON_VERSION" | cut -d. -f2)
if [ "$MAJOR" -lt 3 ] || { [ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 8 ]; }; then
    echo "❌ Python 3.8+ required, found $PYTHON_VERSION"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_SRC="$SCRIPT_DIR/skill-src"

if [ ! -d "$SKILL_SRC" ]; then
    echo "❌ skill-src directory not found: $SKILL_SRC"
    exit 1
fi

# Detect Agent
AGENT="${CURRENT_AGENT:-}"

if [ -z "$AGENT" ]; then
    CONFIG_PATH="$HOME/.agent-skill-config.yaml"
    if [ -f "$CONFIG_PATH" ]; then
        AGENT=$(sed -n 's/^current_agent:[[:space:]]*//p' "$CONFIG_PATH" 2>/dev/null | head -1 || echo "")
    fi
fi

if [ -z "$AGENT" ]; then
    AGENT=$(python3 "$SKILL_SRC/scripts/agent_detector.py" 2>/dev/null | sed -n 's/.*"agent":[[:space:]]*"\([^"]*\)".*/\1/p' | head -1 || echo "trae")
fi

echo "✅ Detected Agent: $AGENT"

# Get skill root directory
SKILL_ROOT=$(python3 -c "
import sys
sys.path.insert(0, '$SKILL_SRC/scripts')
from agent_detector import get_skill_root
print(get_skill_root('$AGENT'))
" 2>/dev/null || echo "$HOME/.trae-cn/skills")

echo "📁 Skill root directory: $SKILL_ROOT"

# Create target directory and copy files
TARGET_DIR="$SKILL_ROOT/auto-find-skill"
mkdir -p "$TARGET_DIR"
cp -r "$SKILL_SRC"/* "$TARGET_DIR/"

echo "📋 Skill files copied to: $TARGET_DIR"

# Generate initial index
INDEX_GENERATOR="$TARGET_DIR/scripts/index_generator.py"
if [ -f "$INDEX_GENERATOR" ]; then
    echo "🔄 Generating initial index..."
    python3 "$INDEX_GENERATOR" zh-CN || echo "⚠️ Index generation failed, you can run it manually later"
fi

echo ""
echo "🎉 Installation complete!"
echo "   Agent: $AGENT"
echo "   Skill directory: $TARGET_DIR"
echo "   Try typing '找技能' in $AGENT to test"
