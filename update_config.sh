#!/bin/bash
# 快速更新 C++ IntelliSense 配置的便捷脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="$(dirname "$SCRIPT_DIR")"

echo "🔍 正在检测 Python/PyTorch/CUDA 路径..."
echo ""

cd "$WORKSPACE_DIR"
python3 .vscode/generate_cpp_config.py

echo ""
echo "✅ 配置更新完成！"
echo ""
echo "💡 提示: 如果 IntelliSense 没有立即生效，请："
echo "   1. 重新加载 VSCode 窗口 (Ctrl+Shift+P -> Developer: Reload Window)"
echo "   2. 或重启 C++ 扩展 (Ctrl+Shift+P -> C/C++: Reset IntelliSense Database)"
