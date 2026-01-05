#!/bin/bash
# MP3标签规范化工具 - 启动脚本

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# 激活虚拟环境并运行程序
source "$SCRIPT_DIR/venv/bin/activate"
python3 "$SCRIPT_DIR/mp3_labeler.py" "$@"
