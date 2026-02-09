#!/bin/bash
set -e

echo "=== LearnEng 影子跟读练习应用 - 安装脚本 ==="

# Check for conda or ffmpeg
if command -v ffmpeg &> /dev/null; then
    echo "ffmpeg already installed."
elif command -v conda &> /dev/null; then
    echo "Installing ffmpeg via conda..."
    conda install -c conda-forge ffmpeg -y
elif [ -x /opt/anaconda3/bin/conda ]; then
    echo "Installing ffmpeg via conda..."
    /opt/anaconda3/bin/conda install -c conda-forge ffmpeg -y
else
    echo "Warning: ffmpeg not found. Please install ffmpeg manually."
    echo "  macOS: brew install ffmpeg"
    echo "  conda: conda install -c conda-forge ffmpeg"
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create data directories
mkdir -p data/audio data/recordings

echo ""
echo "=== 安装完成！==="
echo "运行方式: python app.py"
echo "然后打开浏览器访问: http://localhost:5000"
